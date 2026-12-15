from qiskit import QuantumCircuit
from src.reversible_gates import primitive


def gate(name):
    if name in ("x","cx","ccx","cswap"):
        return primitive(name)
    widths = {"y":1,"z":1,"h":1,"cz":2,"swap":2,"ch":2}
    qc = QuantumCircuit(widths[name], name=name)
    getattr(qc,name)(*range(qc.num_qubits))
    return qc


def triple_and(design):
    """XOR abc into target 3. Optional wire 4 is restored to its starting value."""
    if design=="direct":
        qc=QuantumCircuit(4,name="and3_direct")
        qc.mcx([0,1,2],3)
        return qc
    if design not in ("clean","borrowed"): raise ValueError(design)
    qc=QuantumCircuit(5,name="and3_"+design)
    if design=="borrowed": qc.ccx(4,2,3)
    qc.ccx(0,1,4)
    qc.ccx(4,2,3)
    qc.ccx(0,1,4)
    return qc


def compute_copy():
    qc = QuantumCircuit(4,name="and_into_output")
    qc.ccx(0,1,2)
    qc.cx(2,3)
    qc.ccx(0,1,2)
    return qc
