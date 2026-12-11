from qiskit import QuantumCircuit


def primitive(name):
    width = {"x": 1, "cx": 2, "ccx": 3, "cswap": 3}[name]
    circuit = QuantumCircuit(width, name=name)
    getattr(circuit, name)(*range(width))
    return circuit


def gate_reference(name, word):
    values = list(map(int, word))
    if name == "x":
        values[0] ^= 1
    elif name == "cx":
        values[1] ^= values[0]
    elif name == "ccx":
        values[2] ^= values[0] & values[1]
    elif name == "cswap" and values[0]:
        values[1], values[2] = values[2], values[1]
    return "".join(map(str, values))
