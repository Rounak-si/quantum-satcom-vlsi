"""BB84 and entangled-pair Bell/key settings. One true single photon per emission."""
from math import pi,sqrt
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix,Kraus,state_fidelity
from .security import process,Discussion

SET_A=(0,pi/2)
SET_B=(pi/4,-pi/4,0)
Z=np.diag([1,-1])
X=np.array([[0,1],[1,0]])


def disturbance(state,wire,link):
    rot=QuantumCircuit(1)
    rot.ry(2*link.rotation_rad,0)
    state=state.evolve(rot,qargs=[wire])
    return state.evolve(Kraus([sqrt(1-link.phase_flip)*np.eye(2),sqrt(link.phase_flip)*Z]),qargs=[wire])


def intercept(state,wire,basis):
    observable=(Z,X)[basis]
    # Unread projective measurement followed by preparation of the measured eigenstate.
    ops=[(np.eye(2)+sign*observable)/2 for sign in (1,-1)]
    return state.evolve(Kraus(ops),qargs=[wire])


def received(state,wire,attack,link,prep_basis=0):
    if attack=="intercept":
        state=DensityMatrix((intercept(state,wire,0).data+intercept(state,wire,1).data)/2)
    elif attack=="wrong_basis":
        # Deliberate oracle stress test: assumes the simulator knows the sender basis.
        state=intercept(state,wire,1-prep_basis)
    elif attack=="z_measure":
        state=intercept(state,wire,0)
    elif attack=="invert":
        state=state.evolve(X,qargs=[wire])
    elif attack!="none":
        raise ValueError(attack)
    return disturbance(state,wire,link)


def bb_prepare(bit,basis):
    qc=QuantumCircuit(1)
    if bit: qc.x(0)
    if basis: qc.h(0)
    return qc


def bb_trial(bit,basis,bob_basis,eve_basis=None):
    qc=QuantumCircuit(1,2,name="BB84")
    qc.compose(bb_prepare(bit,basis),inplace=True)
    if eve_basis is not None:
        if eve_basis: qc.h(0)
        qc.measure(0,0); qc.reset(0)
        with qc.if_test((qc.clbits[0],True)): qc.x(0)
        if eve_basis: qc.h(0)
    if bob_basis: qc.h(0)
    qc.measure(0,1)
    return qc


def bell_pair():
    qc=QuantumCircuit(2,name="Bell_pair")
    qc.h(0);qc.cx(0,1)
    return qc


def e91_trial(a,b):
    qc=QuantumCircuit(2,2,name="E91")
    qc.compose(bell_pair(),inplace=True)
    qc.ry(-SET_A[a],0);qc.ry(-SET_B[b],1)
    qc.measure([0,1],[0,1])
    return qc


def bb84(rng,n,signal_fraction,link,attack,discussion=None):
    a=rng.integers(0,2,n,dtype=np.uint8)
    basis=rng.integers(0,2,n,dtype=np.uint8)
    bob_basis=rng.integers(0,2,n,dtype=np.uint8)
    b=np.empty(n,dtype=np.uint8)
    for abit in (0,1):
        for ab in (0,1):
            rho=received(DensityMatrix.from_instruction(bb_prepare(abit,ab)),0,attack,link,ab)
            for bb in (0,1):
                r=rho.evolve(bb_prepare(0,bb))
                p=signal_fraction*float(r.probabilities()[1])+(1-signal_fraction)*.5
                idx=(a==abit)&(basis==ab)&(bob_basis==bb)
                b[idx]=rng.random(int(idx.sum()))<np.clip(p,0,1)
    if discussion: discussion.publish('basis',basis.tobytes()+bob_basis.tobytes())
    keep=basis==bob_basis
    return a[keep],b[keep],{},True


def e91(rng,n,signal_fraction,link,attack,discussion=None):
    ai=rng.integers(0,2,n)
    bi=rng.integers(0,3,n)
    if discussion: discussion.publish('settings',ai.astype('u1').tobytes()+bi.astype('u1').tobytes())
    rho=received(DensityMatrix.from_instruction(bell_pair()),1,attack,link)
    stats={}
    margins=[]
    for a in range(2):
        for b in range(3):
            rot=QuantumCircuit(2)
            rot.ry(-SET_A[a],0);rot.ry(-SET_B[b],1)
            prob=np.maximum(0,rho.evolve(rot).probabilities())
            prob=signal_fraction*prob+(1-signal_fraction)/4
            k=int(((ai==a)&(bi==b)).sum())
            outcomes=rng.choice(4,k,p=prob/prob.sum())
            alice=(outcomes%2).astype(np.uint8)
            bob=(outcomes//2).astype(np.uint8)
            if a==0 and b==2:
                key_a,key_b=alice,bob
            if b<2:
                if discussion: discussion.publish(f"bell{a}{b}",alice.tobytes()+bob.tobytes())
                corr=float(np.mean(1-2*(alice!=bob).astype(int))) if k else 0.
                stats[f"E{a}{b}"]=corr
                stats[f"N{a}{b}"]=k
                margins.append(sqrt(2*np.log(8/.01)/k) if k else 2)
    s=stats["E00"]+stats["E01"]+stats["E10"]-stats["E11"]
    stats.update(chsh=s,chsh_lower=s-sum(margins))
    return key_a,key_b,stats,stats["chsh_lower"]>2


def session(protocol,link,attack,seed,*,trace=None,key_sink=None,auth_ok=True):
    rng=np.random.default_rng(seed)
    slots,sent,clicks,frac,pdet=link.detections(rng,protocol)
    method={"bb84":bb84,"e91":e91}[protocol]
    discussion=Discussion(b'public deterministic lab bootstrap',f'{protocol}/{link.name}/{attack}/{seed}'.encode())
    a,b,stats,witness=method(rng,clicks,frac,link,attack,discussion)
    if protocol=="bb84":
        fidelity=0.
        for bit in (0,1):
            for basis in (0,1):
                original=DensityMatrix.from_instruction(bb_prepare(bit,basis))
                fidelity+=state_fidelity(original,received(original,0,attack,link,basis))/4
        random_overlap=.5
    else:
        original=DensityMatrix.from_instruction(bell_pair())
        fidelity=state_fidelity(original,received(original,1,attack,link))
        random_overlap=.25
    conditional_fidelity=frac*fidelity+(1-frac)*random_overlap if clicks else None
    metrics=process(a,b,rng,witness=witness,trace=trace,key_sink=key_sink,auth_ok=auth_ok,discussion=discussion)
    return dict(protocol=protocol,channel=link.name,attack=attack,seed=seed,slots=slots,emitted=sent,
                clicks=clicks,conditional_state_fidelity=conditional_fidelity,p_detect_model=pdet if link.available else 0,
                p_detect_observed=clicks/sent if sent else 0,
                sifted_per_s=len(a)/link.window_seconds,accepted_per_s=metrics["accepted_bits"]/link.window_seconds,
                auth_messages=discussion.next_seq,auth_payload_plus_tag_bytes=discussion.public_bytes,**metrics),stats
