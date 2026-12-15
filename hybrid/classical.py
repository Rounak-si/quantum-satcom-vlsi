"""Classical correction contract and reversible compute-copy-uncompute implementation."""
from qiskit import QuantumCircuit
from src.linear_codes import HAMMING
from src.telemetry_system import transmitter, receiver
from src.channel_model import bits

POSITIONS = (3, 5, 6, 7, 1, 2, 4)


def encoder(extended):
    n = 7 + int(extended)
    circuit = QuantumCircuit(n, name="secded_tx" if extended else "hamming_tx")
    circuit.compose(transmitter(HAMMING), range(7), inplace=True)
    if extended:
        for i in range(7):
            circuit.cx(i, 7)
    return circuit


def decode(word):
    bits(word)
    if len(word) not in (7, 8):
        raise ValueError("packet length must be seven or eight")
    address = 0
    for bit, pos in zip(word[:7], POSITIONS, strict=True):
        if bit == "1":
            address ^= pos
    extended = len(word) == 8
    odd = word.count("1") % 2 if extended else 0
    location = None
    if address and (not extended or odd):
        location = POSITIONS.index(address)
    elif extended and odd:
        location = 7
    status = "applied" if location is not None else ("uncorrectable" if address else "clean")
    mask = "".join(str(int(i == location)) for i in range(len(word)))
    payload = "".join(str(int(a) ^ int(b)) for a, b in zip(word[:4],mask[:4]))
    syndrome = format(address,"03b")[::-1] + (str(odd) if extended else "")
    return syndrome, mask, payload, status


def layout(extended):
    n, r = 7 + int(extended), 3 + int(extended)
    return dict(packet=list(range(n)), syndrome=list(range(n,n+r)),
                mask=list(range(n+r,2*n+r)), payload=list(range(2*n+r,2*n+r+4)),
                scratch=list(range(2*n+r+4,2*n+r+5+int(extended))))


def correction(extended):
    wires = layout(extended)
    p, s, m, d, scratch = wires.values()
    qc = QuantumCircuit(scratch[-1]+1, name="secded_rx" if extended else "hamming_rx")
    qc.compose(receiver(HAMMING),p[:7]+s[:3],inplace=True)
    if extended:
        for wire in p:
            qc.cx(wire,s[3])
    for index, address in enumerate(POSITIONS + ((0,) if extended else ())):
        negative = [s[b] for b in range(3) if not address & (1 << b)]
        for wire in negative:
            qc.x(wire)
        qc.ccx(s[0],s[1],scratch[0])
        if extended:
            qc.ccx(scratch[0],s[2],scratch[1])
            qc.ccx(scratch[1],s[3],m[index])
            qc.ccx(scratch[0],s[2],scratch[1])
        else:
            qc.ccx(scratch[0],s[2],m[index])
        qc.ccx(s[0],s[1],scratch[0])
        for wire in negative:
            qc.x(wire)
    for a,b,c in zip(p[:4],m[:4],d):
        qc.cx(a,c)
        qc.cx(b,c)
    return qc


def basis_apply(circuit, inputs):
    """Walk the actual Qiskit reversible netlist, using Python ints as bit lanes."""
    values = list(inputs)
    for item in circuit.data:
        q = [circuit.find_bit(w).index for w in item.qubits]
        if item.operation.name == "x":
            values[q[0]] ^= 1
        elif item.operation.name == "cx":
            values[q[1]] ^= values[q[0]]
        elif item.operation.name == "ccx":
            values[q[2]] ^= values[q[0]] & values[q[1]]
        else:
            raise ValueError(item.operation.name)
    return values
