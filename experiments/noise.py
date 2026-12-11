"""Illustrative device-error models applied to logical gates without optimization."""
from math import sqrt
from qiskit_aer import AerSimulator
from qiskit_aer.noise import (NoiseModel, ReadoutError, amplitude_damping_error,
                               depolarizing_error, pauli_error)
from src.linear_codes import parity
from src.telemetry_system import telemetry
from .common import RAW, SEED, write_csv

SHOTS = 4096
RATE = 0.02


def model(family):
    noise = NoiseModel()
    if family == "readout":
        noise.add_all_qubit_readout_error(ReadoutError([[1-RATE,RATE],[RATE,1-RATE]]))
    elif family == "cx_depolarizing":
        noise.add_all_qubit_quantum_error(depolarizing_error(RATE,2), ["cx"])
    elif family == "x_amplitude_damping":
        noise.add_all_qubit_quantum_error(amplitude_damping_error(RATE), ["x"])
    elif family in ("x_bit_flip","x_phase_flip"):
        pauli = "X" if family == "x_bit_flip" else "Z"
        noise.add_all_qubit_quantum_error(pauli_error([(pauli,RATE),("I",1-RATE)]), ["x"])
    elif family != "ideal":
        raise ValueError(family)
    return noise


def run():
    rows = []
    for family in ("ideal","x_bit_flip","x_phase_flip","cx_depolarizing","readout","x_amplitude_damping"):
        backend = AerSimulator(method="density_matrix",noise_model=model(family),max_parallel_threads=1)
        for mask in ("00000","00001"):
            circuit = telemetry(parity(4),"1011",mask,capture_tx=False)
            counts = backend.run(circuit,shots=SHOTS,seed_simulator=SEED).result().get_counts()
            expected = mask.count("1") % 2
            wrong = sum(count for key,count in counts.items() if int(key[0]) != expected)
            freq = wrong / SHOTS
            z = 1.96
            den = 1 + z*z/SHOTS
            center = (freq+z*z/(2*SHOTS))/den
            half = z*sqrt(freq*(1-freq)/SHOTS+z*z/(4*SHOTS**2))/den
            rows.append(dict(model=family,data="1011",mask=mask,expected_syndrome=expected,
                             shots=SHOTS,seed=SEED,rate=RATE if family!="ideal" else 0,
                             wrong=wrong,fraction=freq,ci95_low=max(0,center-half),
                             ci95_high=min(1,center+half),counts=str(dict(sorted(counts.items())))))
            if family in ("ideal","x_phase_flip"):
                assert wrong == 0
    write_csv(RAW / "noise.csv",rows)


if __name__ == "__main__":
    run()
