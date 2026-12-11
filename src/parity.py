"""Data-preserving XOR into an arbitrary target. Temporary work returns to zero."""
from qiskit import QuantumCircuit

DESIGNS = ("sequential", "borrowed_tree", "clean_pairs", "line_sweep")


def parity_block(width, design="sequential"):
    if width < 1 or design not in DESIGNS:
        raise ValueError("invalid width or architecture")
    extra = (width + 1) // 2 if design == "clean_pairs" else 0
    circuit = QuantumCircuit(width + 1 + extra, name=design)
    target = width
    if design == "sequential":
        for wire in range(width):
            circuit.cx(wire, target)
        return circuit
    operations = []
    if design == "borrowed_tree":
        active = list(range(width))
        while len(active) > 1:
            # Each pair uses its right data wire as a temporary accumulator.
            operations.extend(zip(active[::2], active[1::2]))
            active = active[1::2] + (active[-1:] if len(active) % 2 else [])
        roots = active
    elif design == "line_sweep":
        operations = [(i, i + 1) for i in range(width - 1)]
        roots = [width - 1]
    else:
        roots = list(range(width + 1, width + 1 + extra))
        operations = [(i, roots[i // 2]) for i in range(width)]
    for control, dest in operations:
        circuit.cx(control, dest)
    for root in roots:
        circuit.cx(root, target)
    for control, dest in reversed(operations):
        circuit.cx(control, dest)
    return circuit
