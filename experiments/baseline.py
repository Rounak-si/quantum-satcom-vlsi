"""Fail fast on the original five-qubit experiment and its entire reversible truth table."""
import os
import subprocess
import sys
from qiskit import QuantumCircuit
from src.parity import parity_block
from src.telemetry_system import prepare
from .common import ROOT, RAW, observations, write_csv


def run():
    log = subprocess.run([sys.executable, str(ROOT / "examples/day4_original.py")],
                         capture_output=True, encoding="utf-8", check=True,
                         env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    (ROOT / "logs/day4_stdout.txt").write_text(log.stdout, encoding="utf-8")
    if "{'1': 1024}" not in log.stdout:
        raise AssertionError(log.stdout)
    words = [format(i, "05b") for i in range(32)]
    circuits = []
    for word in words:
        circuit = QuantumCircuit(5, 5)
        prepare(circuit, word)
        circuit.compose(parity_block(4), inplace=True)
        circuit.measure(range(5), range(5))
        circuits.append(circuit)
    rows = []
    for word, output in zip(words, observations(circuits), strict=True):
        expected = word[:4] + str(word.count("1") % 2)
        rows.append(dict(input=word, expected=expected, observed=output, passed=output == expected))
    write_csv(RAW / "generator_truth.csv", rows)
    assert all(row["passed"] for row in rows)
    print("Original 1011 -> {'1': 1024}; generator permutation matched 32/32 inputs.")


if __name__ == "__main__":
    run()
