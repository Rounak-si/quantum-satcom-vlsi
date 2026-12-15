"""Stabilizer encoders, sequential or parallel extraction, and measured feedback."""
from functools import lru_cache
from itertools import product
import numpy as np
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit.quantum_info import state_fidelity

WIDTH = {"bit":3, "phase":3, "shor":9, "steane":7}


def states(seed, random_count=2):
    rng = np.random.default_rng(seed)
    out = {"0":(0.,0.),"1":(np.pi,0.),"+":(np.pi/2,0.),"-":(np.pi/2,np.pi),
           "+i":(np.pi/2,np.pi/2),"-i":(np.pi/2,-np.pi/2),"bell":None}
    for i in range(random_count):
        out[f"random{i}"] = (float(np.arccos(rng.uniform(-1,1))),float(rng.uniform(-np.pi,np.pi)))
    return out


def target(angles):
    if angles is None:
        return np.array([1,0,0,1],complex)/np.sqrt(2)
    theta,phi=angles
    return np.array([np.cos(theta/2),np.exp(1j*phi)*np.sin(theta/2)])


def initialize(qc,angles,reference):
    if angles is None:
        qc.h(0)
        qc.cx(0,reference)
    else:
        qc.ry(angles[0],0)
        qc.rz(angles[1],0)


@lru_cache
def encoder(code):
    n=WIDTH[code]
    qc=QuantumCircuit(n,name=code+"_encode")
    if code in ("bit","phase"):
        qc.cx(0,1)
        qc.cx(0,2)
        if code == "phase":
            qc.h(range(3))
    elif code == "shor":
        qc.cx(0,3)
        qc.cx(0,6)
        for i in (0,3,6):
            qc.h(i)
            qc.cx(i,i+1)
            qc.cx(i,i+2)
    elif code=="steane":
        # First column is logical X; three dual-code columns form the stabilizer sum.
        columns = [[1]*7] + [[((i+1)>>b)&1 for i in range(7)] for b in range(3)]
        for e in np.eye(7,dtype=int):
            trial = np.array(columns+[e.tolist()],dtype=np.uint8).T.copy()
            if binary_rank(trial)==len(columns)+1:
                columns.append(e.tolist())
        matrix=np.array(columns,dtype=np.uint8).T.copy()
        ops=[]
        for i in range(n):
            j=next(j for j in range(i,n) if matrix[j,i])
            if i!=j:
                matrix[[i,j]]=matrix[[j,i]]
                ops.append(("swap",i,j))
            for j in range(n):
                if j!=i and matrix[j,i]:
                    matrix[j]^=matrix[i]
                    ops.append(("cx",i,j))
        qc.h([1,2,3])
        for op,a,b in reversed(ops):
            getattr(qc,op)(a,b)
    return qc


def binary_rank(matrix):
    a=matrix.copy()
    rank=0
    for col in range(a.shape[1]):
        candidates=np.flatnonzero(a[rank:,col])
        if not len(candidates): continue
        j=rank+int(candidates[0])
        a[[rank,j]]=a[[j,rank]]
        for i in range(rank+1,len(a)):
            if a[i,col]: a[i]^=a[rank]
        rank+=1
    return rank


@lru_cache
def checks(code):
    if code in ("bit","phase"):
        axis="Z" if code=="bit" else "X"
        return [(axis,(0,1)),(axis,(1,2))]
    if code=="shor":
        return [("Z",(j+k,j+k+1)) for j in (0,3,6) for k in (0,1)]+[
            ("X",tuple(range(6))),("X",tuple(range(3,9)))]
    rows=[tuple(i for i in range(7) if (i+1)&(1<<b)) for b in range(3)]
    return [(axis,row) for axis in ("Z","X") for row in rows]


def syndrome(code,errors):
    result=0
    for j,(axis,row) in enumerate(checks(code)):
        parity=sum(q in row and pauli!=axis for pauli,q in errors)%2
        result |= parity<<j
    return result


def errors(code):
    axes={"bit":"X","phase":"Z","shor":"XYZ","steane":"XYZ"}[code]
    return list(product(axes,range(WIDTH[code])))


@lru_cache
def recovery(code):
    table={}
    for error in errors(code):
        table.setdefault(syndrome(code,[error]),error)
    return table


def extract_one(qc,axis,row,anc,clbit,flip_readout=False,hook=False):
    qc.reset(anc)
    if axis=="X":
        qc.h(anc)
    for i,q in enumerate(row):
        if axis=="Z": qc.cx(q,anc)
        else: qc.cx(anc,q)
        if hook and i==0:
            getattr(qc,"z" if axis=="Z" else "x")(anc)
    if axis=="X":
        qc.h(anc)
    if flip_readout: qc.x(anc)
    qc.measure(anc,clbit)


def experiment(code,angles,injected=(),*,parallel=False,readout_flip=None,
               hook=None,bad_command=False,save=True,rounds=1,verify_codespace=False):
    n=WIDTH[code]
    stabilizers=checks(code)
    anc_count=len(stabilizers) if parallel else 1
    q=QuantumRegister(n+anc_count+int(angles is None),"q")
    s=ClassicalRegister(len(stabilizers),"syn")
    if rounds not in (1,3): raise ValueError("one or three extraction rounds required")
    registers=[s]+[ClassicalRegister(len(stabilizers),f"syn{k}") for k in range(1,rounds)]
    qc=QuantumCircuit(q,*registers,name=code+"_recovery")
    reference=len(q)-1
    initialize(qc,angles,reference)
    enc=encoder(code)
    qc.compose(enc,range(n),inplace=True)
    for axis,wire in injected: getattr(qc,axis.lower())(wire)
    from qiskit.circuit.classical import expr
    for k,reg in enumerate(registers):
        for j,(axis,row) in enumerate(stabilizers):
            extract_one(qc,axis,row,n+j if parallel else n,reg[j],k==0 and j==readout_flip,k==0 and j==hook)
    if rounds==3:
        a,b,c=registers
        majority=expr.bit_or(expr.bit_and(a,b),expr.bit_or(expr.bit_and(a,c),expr.bit_and(b,c)))
    for value,(axis,wire) in recovery(code).items():
        condition=(s,value) if rounds==1 else expr.equal(majority,value)
        with qc.if_test(condition):
            getattr(qc,axis.lower())((wire+int(bad_command))%n)
    if verify_codespace:
        post=ClassicalRegister(len(stabilizers),"post")
        qc.add_register(post)
        for j,(axis,row) in enumerate(stabilizers):
            extract_one(qc,axis,row,n,post[j])
    qc.compose(enc.inverse(),range(n),inplace=True)
    if save:
        qc.save_density_matrix([0,reference] if angles is None else [0],label="decoded")
    return qc


def fidelity(result,i,angles):
    return float(state_fidelity(result.data(i)["decoded"],target(angles)))
