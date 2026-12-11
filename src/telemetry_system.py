"""Composition and measurement. Display-order characters advance with wire number."""
from qiskit import QuantumCircuit
from .channel_model import apply_mask, bits


def prepare(circuit, data):
    apply_mask(circuit, range(len(data)), bits(data))


def transmitter(code):
    circuit = QuantumCircuit(code.length, name="TX")
    for j, row in enumerate(code.rows):
        for source in row:
            circuit.cx(source, code.width + j)
    return circuit


def receiver(code):
    circuit = QuantumCircuit(code.length + code.checks, name="RX")
    for j, row in enumerate(code.rows):
        dest = code.length + j
        for source in row:
            circuit.cx(source, dest)
        circuit.cx(code.width + j, dest)
    return circuit


def telemetry(code, data, mask, capture_tx=True):
    bits(data, code.width)
    bits(mask, code.length)
    n, r = code.length, code.checks
    offset = n if capture_tx else 0
    circuit = QuantumCircuit(n + r, offset + n + r)
    prepare(circuit, data)
    circuit.compose(transmitter(code), range(n), inplace=True)
    if capture_tx:
        circuit.measure(range(n), range(n))
    apply_mask(circuit, range(n), mask)
    circuit.compose(receiver(code), inplace=True)
    circuit.measure(range(n + r), range(offset, offset + n + r))
    return circuit
