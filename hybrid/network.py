"""Dynamic circuits with actual Bell measurements and classical feedforward."""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import state_fidelity
from .qec import initialize,target,states
from .evidence import IDEAL,SEED,SETTINGS,require,table


def teleport(angles,correct=True,save=True):
    qc=QuantumCircuit(4 if angles is None else 3,2,name="teleport")
    initialize(qc,angles,3)
    qc.h(1);qc.cx(1,2)
    qc.cx(0,1);qc.h(0)
    qc.measure(0,0);qc.measure(1,1)
    if correct:
        with qc.if_test((qc.clbits[1],True)): qc.x(2)
        with qc.if_test((qc.clbits[0],True)): qc.z(2)
    if save: qc.save_density_matrix([2,3] if angles is None else [2],label="end")
    return qc


def swap(correct=True,save=True):
    qc=QuantumCircuit(4,2,name="entanglement_swap")
    qc.h(0);qc.cx(0,1);qc.h(2);qc.cx(2,3)
    qc.cx(1,2);qc.h(1);qc.measure(1,0);qc.measure(2,1)
    if correct:
        with qc.if_test((qc.clbits[1],True)): qc.x(3)
        with qc.if_test((qc.clbits[0],True)): qc.z(3)
    if save: qc.save_density_matrix([0,3],label="end")
    return qc


def trials(out,profile):
    rows=[]
    shots=SETTINGS["profiles"][profile]["network_shots"]
    for name,angles in states(SEED).items():
        for corrected in (False,True):
            res=IDEAL.run(teleport(angles,corrected),shots=shots,seed_simulator=SEED).result()
            rho=res.data(0)["end"]
            f=float(state_fidelity(rho,target(angles)))
            expected=1 if corrected else (.25 if angles is None else .5)
            require(abs(f-expected)<(.12 if not corrected else 1e-9),(name,f))
            rows.append(dict(task="teleport",state=name,feedforward=int(corrected),shots=shots,
                             target_fidelity=expected,observed=f,counts=str(dict(sorted(res.get_counts().items())))))
    for corrected in (False,True):
        res=IDEAL.run(swap(corrected),shots=shots,seed_simulator=SEED).result()
        f=float(state_fidelity(res.data(0)["end"],target(None)))
        expected=1 if corrected else .25
        require(abs(f-expected)<(.12 if not corrected else 1e-9),f)
        rows.append(dict(task="swap",state="bell",feedforward=int(corrected),shots=shots,
                         target_fidelity=expected,observed=f,counts=str(dict(sorted(res.get_counts().items())))))
    table(out,"network_fidelity",rows)
    # Geometric heralds on two independent links. Waiting memory is Werner-depolarized.
    rng=np.random.default_rng(SEED)
    stats=[]
    for p in (.01,.05,.20):
        for memory in (.01,.10,1.0):
            n=10_000
            slot=.002
            a,b=rng.geometric(p,(2,n))
            waiting=np.abs(a-b)*slot
            completed=rng.random(n)<.5
            visibility=((4*.98-1)/3)**2*np.exp(-waiting/memory)
            elapsed=np.maximum(a,b)*slot+.001
            stats.append(dict(link_success=p,slot_s=slot,herald_and_swap_signal_s=.001,
                              memory_T_s=memory,pair_F=.98,swap_success=.5,trials=n,
                              mean_attempts=float(np.mean(a+b)),mean_latency_per_attempt_s=float(elapsed.mean()),
                              pairs_per_s=float(completed.sum()/elapsed.sum()),
                              fidelity_on_success=float(np.mean((1+3*visibility[completed])/4))))
    table(out,"repeater",stats)
