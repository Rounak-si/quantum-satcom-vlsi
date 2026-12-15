import numpy as np
from qiskit import QuantumCircuit,transpile
from qiskit.quantum_info import Operator,Statevector
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel,depolarizing_error
from . import gates,qec
from .evidence import table,require,SEED,IDEAL


def run(out,profile):
    rows=[]
    for mode in ("direct","clean","borrowed"):
        block=gates.triple_and(mode)
        n=block.num_qubits
        op=Operator(block).data
        for word in range(2**n):
            if mode=="clean" and word&16: continue
            expected=word^(8 if word&7==7 else 0)
            require(abs(op[expected,word]-1)<1e-9,(mode,word))
        for strength in (0.,.01):
            noise=NoiseModel()
            if strength: noise.add_all_qubit_quantum_error(depolarizing_error(strength,2),["cx"])
            sim=AerSimulator(method="density_matrix",noise_model=noise,max_parallel_threads=1)
            qc=QuantumCircuit(n,n)
            qc.x([0,1,2])
            if mode=="borrowed": qc.h(4)
            qc.compose(block,inplace=True)
            if mode=="borrowed": qc.h(4)
            qc.measure(range(n),range(n))
            compiled=transpile(qc,basis_gates=["cx","rz","sx","x"],optimization_level=0,seed_transpiler=SEED)
            shots=2048
            result=sim.run(compiled,shots=shots,seed_simulator=SEED).result()
            count=result.get_counts().get(format(15,f"0{n}b"),0)
            if strength==0: require(count==shots,mode)
            rows.append(dict(design=mode,qubits=n,noise_lambda=strength,shots=shots,
                             joint_correct=count,cx=compiled.count_ops().get("cx",0)))
    table(out,"ancilla_comparison",rows)
    results=[]
    for code in qec.WIDTH:
        for separate in (False,True):
            # Compare a nontrivial single error with an entangled reference.
            e=qec.errors(code)[-1]
            qc=qec.experiment(code,None,[e],parallel=separate)
            res=IDEAL.run(qc,shots=1,seed_simulator=SEED).result()
            f=qec.fidelity(res,0,None)
            require(f>1-1e-9 and int(next(iter(res.get_counts())),2)==qec.syndrome(code,[e]),code)
            results.append(dict(code=code,separate=int(separate),allocated_qubits=qc.num_qubits,
                                error=str(e),bell_fidelity=f))
    table(out,"extraction_comparison",results)
