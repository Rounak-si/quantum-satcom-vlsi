
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

# Create 5 qubits and 1 classical bit
qc = QuantumCircuit(5, 1)

# Input telemetry data: A=1, B=0, C=1, D=1
qc.x(0)  # A = 1
qc.x(2)  # C = 1
qc.x(3)  # D = 1

# Four Feynman (CNOT) gates
# Each data bit controls the ancilla q[4]
qc.cx(0, 4)  # A -> T
qc.cx(1, 4)  # B -> T
qc.cx(2, 4)  # C -> T
qc.cx(3, 4)  # D -> T

# Measure the final parity bit
qc.measure(4, 0)

# Display circuit
print("Reversible Parity Generator:")
print(qc.draw())

# Simulate the circuit
simulator = AerSimulator()
compiled_circuit = transpile(qc, simulator)

result = simulator.run(
    compiled_circuit,
    shots=1024
).result()

counts = result.get_counts()

print("Simulation Results:", counts)

# Display parity
for output, frequency in counts.items():
    print("Parity bit:", output)
    print("Number of occurrences:", frequency)
