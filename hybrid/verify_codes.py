from itertools import batched
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel,depolarizing_error
from src.reference import encode
from src.telemetry_system import prepare,telemetry
from src.linear_codes import CRC3,GRID
from . import classical,qec,gates
from .evidence import IDEAL,SEED,SETTINGS,table,require


def classical_trials(out):
    rows=[]
    sim=AerSimulator(method="matrix_product_state",max_parallel_threads=1)
    for extended in (False,True):
        enc=classical.encoder(extended)
        decoder=classical.correction(extended)
        n=enc.num_qubits
        pad=decoder.num_qubits-n
        # All possible received words simulated once through the fixed reversible netlist.
        outputs={}
        for i in range(2**n):
            word=format(i,f"0{n}b")
            result=classical.basis_apply(decoder,list(map(int,word))+[0]*pad)
            registers=["".join(str(result[q]) for q in group) for group in classical.layout(extended).values()]
            syn,mask,payload,status=classical.decode(word)
            require(registers==[word,syn,mask,payload,"0"*len(registers[-1])],word)
            outputs[word]=(syn,mask,payload,status)
        for d in range(16):
            data=format(d,"04b")
            expected=encode("hamming74",data)
            if extended: expected+=str(expected.count("1")%2)
            tx="".join(map(str,classical.basis_apply(enc,list(map(int,data))+[0]*(n-4))))
            require(tx==expected,data)
            for error in range(2**n):
                e=format(error,f"0{n}b")
                rx=format(int(tx,2)^error,f"0{n}b")
                syn,mask,payload,status=outputs[rx]
                wt=e.count("1")
                if wt<=1:
                    require(mask==e and payload==data and status==("applied" if wt else "clean"),rx)
                if extended and wt==2:
                    require(status=="uncorrectable" and mask=="0"*8,rx)
                rows.append(dict(code="SECDED84" if extended else "Hamming74",data=data,tx=tx,error=e,rx=rx,
                                 syndrome=syn,correction_mask=mask,corrected_data=payload,status=status,
                                 recovered=int(data==payload),weight=wt))
        samples=[]
        for word in [format(i,f"0{n}b") for i in (0,1,3,7,29,2**n-1)]:
            qc=QuantumCircuit(decoder.num_qubits,decoder.num_qubits)
            prepare(qc,word)
            qc.compose(decoder,inplace=True)
            qc.measure(range(qc.num_qubits),range(qc.num_qubits))
            samples.append(qc)
        result=sim.run(samples,shots=1,seed_simulator=SEED).result()
        for i,qc in enumerate(samples):
            word=format((0,1,3,7,29,2**n-1)[i],f"0{n}b")
            syn,mask,payload,_=outputs[word]
            expected=word+syn+mask+payload+"0"*(1+int(extended))
            require(next(iter(result.get_counts(i)))[::-1]==expected,word)
        # Superposed input and clean work. A successful inverse restores relative phase.
        qc=QuantumCircuit(decoder.num_qubits,decoder.num_qubits)
        qc.h(0); qc.s(0)
        qc.compose(decoder,inplace=True)
        qc.compose(decoder.inverse(),inplace=True)
        qc.sdg(0); qc.h(0)
        qc.measure(range(qc.num_qubits),range(qc.num_qubits))
        require(sim.run(qc,shots=64,seed_simulator=SEED).result().get_counts()=={"0"*qc.num_qubits:64},"inverse")
    table(out,"correction_vectors",rows)
    evidence=[]
    for name in ("x","y","z","h","cx","cz","ccx","swap","cswap","ch","compute_copy"):
        block=gates.compute_copy() if name=="compute_copy" else gates.gate(name)
        identity=Operator(block.compose(block.inverse())).data
        residual=float(np.max(np.abs(identity-np.eye(len(identity)))))
        require(residual<1e-10,name)
        evidence.append(dict(circuit=name,dimension=len(identity),max_identity_residual=residual))
    table(out,"unitary_identity",evidence)
    for code in (CRC3,GRID):
        for mask in ("0"*code.length,"1"+"0"*(code.length-1)):
            qc=telemetry(code,"1011",mask)
            got=next(iter(IDEAL.run(qc,shots=1).result().get_counts()))[::-1]
            from src.reference import expected
            require(got=="".join(expected(code.name,"1011",mask)),code.name)


def quantum_trials(out,profile):
    rows=[]
    states=qec.states(SEED,SETTINGS["profiles"][profile]["random_states"])
    for code in qec.WIDTH:
        jobs=[(label,angles,err) for label,angles in states.items()
              for err in [(),*[(e,) for e in qec.errors(code)]]]
        for batch in batched(jobs,24):
            circuits=[qec.experiment(code,angles,err) for _,angles,err in batch]
            result=IDEAL.run(circuits,shots=1,seed_simulator=SEED).result()
            for i,(label,angles,err) in enumerate(batch):
                observed=int(next(iter(result.get_counts(i))),2)
                expected=qec.syndrome(code,err)
                f=qec.fidelity(result,i,angles)
                require(observed==expected and f>1-1e-9,(code,label,err,observed,expected,f))
                rows.append(dict(code=code,state=label,theta="" if angles is None else angles[0],
                                 phi="" if angles is None else angles[1],error=str(err),expected_syn=expected,
                                 observed_syn=observed,fidelity=f))
    table(out,"quantum_recovery",rows)


def faults(out,profile):
    rows=[]
    for code in qec.WIDTH:
        for name,err,options in [
            ("clean",(),{}),("single",(qec.errors(code)[0],),{}),
            ("two_data",((qec.errors(code)[0][0],0),(qec.errors(code)[0][0],1)),{}),
            ("readout_flip",(),dict(readout_flip=0)),("ancilla_hook",(),dict(hook=0)),
            ("bad_command",(qec.errors(code)[0],),dict(bad_command=True)),
            ("three_readouts",(),dict(readout_flip=0,rounds=3))]:
            qc=qec.experiment(code,None,err,verify_codespace=True,**options)
            res=IDEAL.run(qc,shots=1,seed_simulator=SEED).result()
            rows.append(dict(code=code,fault=name,measurements=next(iter(res.get_counts())),
                             residual_syndrome=int(next(iter(res.get_counts())).split()[0],2),
                             bell_fidelity=qec.fidelity(res,0,None)))
            if name=="three_readouts": require(rows[-1]["bell_fidelity"]>1-1e-9,code)
    table(out,"fault_injection",rows)
    comparison=[]
    # All eight independent bit flip patterns, weighted by their exact probabilities.
    conditional=[]
    for mask in range(8):
        errors=tuple(("X",i) for i in range(3) if mask>>i&1)
        res=IDEAL.run(qec.experiment("bit",None,errors),shots=1,seed_simulator=SEED).result()
        conditional.append(qec.fidelity(res,0,None))
    for p in (0,.01,.05,.10,.25,.5,.75):
        f=sum(conditional[m]*p**m.bit_count()*(1-p)**(3-m.bit_count()) for m in range(8))
        require(abs(f-(1-3*p*p+2*p**3))<1e-9,p)
        comparison.append(dict(data_flip_probability=p,encoded_bell_fidelity=f,bare_fidelity=1-p))
    table(out,"qec_break_even",comparison)
    shots=SETTINGS["profiles"][profile]["noise_shots"]
    noisy=[]
    for strength in (0.,.001,.01):
        noise=NoiseModel()
        if strength:
            noise.add_all_qubit_quantum_error(depolarizing_error(strength,2),["cx"])
        backend=AerSimulator(method="statevector",noise_model=noise,max_parallel_threads=1)
        for code in qec.WIDTH:
            qc=qec.experiment(code,None,())
            result=backend.run(qc,shots=shots,seed_simulator=SEED).result()
            f=qec.fidelity(result,0,None)
            noisy.append(dict(code=code,cx_depolarizing=strength,shots=shots,bell_fidelity=f,
                              logical_entanglement_infidelity=max(0,1-f)))
    table(out,"qec_noise",noisy)
