"""Parity architecture comparison with restored data and clean work wires."""
from random import Random
from qiskit import QuantumCircuit, transpile
from qiskit.transpiler import CouplingMap
from src.linear_codes import CRC3, GRID, HAMMING, parity
from src.parity import DESIGNS, parity_block
from src.telemetry_system import prepare, receiver, transmitter
from .common import PROCESSED, RAW, SEED, observations, write_csv


def mapped(circuit, topology):
    n = circuit.num_qubits
    graph = CouplingMap.from_line(n) if topology == "line" else CouplingMap.from_full(n)
    return transpile(circuit,coupling_map=graph,basis_gates=["cx","rz","sx","x"],
                     initial_layout=list(range(n)),routing_method="basic",
                     optimization_level=1,seed_transpiler=SEED)


def verify_design(width, design, block):
    n = block.num_qubits
    rng = Random(SEED+width)
    values = range(2**(width+1)) if width <= 4 else [0,2**(width+1)-1]+[
        rng.getrandbits(width+1) for _ in range(30)]
    circuits, rows = [], []
    for val in values:
        word = format(val,f"0{width+1}b")
        circuit = QuantumCircuit(n,n)
        prepare(circuit,word)
        circuit.compose(block,inplace=True)
        circuit.measure(range(n),range(n))
        circuits.append(circuit)
        rows.append(dict(width=width,design=design,input=word,
                         expected=word[:-1]+str(word.count("1")%2)+"0"*(n-width-1)))
    for row, got in zip(rows, observations(circuits), strict=True):
        row["observed"] = got
        assert got == row["expected"],row
    for topology in ("full","line"):
        assert observations([mapped(circuits[-1],topology)])[0] == rows[-1]["expected"]
    return rows


def metrics(circuit, topology):
    output = mapped(circuit,topology)
    return dict(topology=topology,logical_gates=circuit.size(),logical_cx=circuit.count_ops().get("cx",0),
                logical_ccx=circuit.count_ops().get("ccx",0),logical_depth=circuit.depth(),
                mapped_gates=output.size(),mapped_depth=output.depth(),
                mapped_two_qubit=sum(len(op.qubits)==2 for op in output.data))


def run():
    rows, checks = [], []
    for width in (1,3,4,8,16,32):
        for design in DESIGNS:
            block = parity_block(width,design)
            checks.extend(verify_design(width,design,block))
            for topology in ("full","line"):
                rows.append(dict(width=width,design=design,qubits=block.num_qubits,
                                 output_ancillas=1,scratch=block.num_qubits-width-1,
                                 garbage=0,**metrics(block,topology)))
    write_csv(PROCESSED / "parity_resources.csv",rows)
    write_csv(RAW / "architecture_checks.csv",checks)
    rows = []
    for code in (parity(4),CRC3,HAMMING,GRID):
        for stage,block in (("TX",transmitter(code)),("RX",receiver(code))):
            for topology in ("full","line"):
                rows.append(dict(code=code.name,stage=stage,qubits=block.num_qubits,
                                 output_ancillas=code.checks,scratch=0,garbage=0,**metrics(block,topology)))
    write_csv(PROCESSED / "code_resources.csv",rows)


if __name__ == "__main__":
    run()
