from qiskit import QuantumCircuit
from .common import ROOT,SEED,IDEAL,write_json


def run():
    circuit=QuantumCircuit(1,1)
    circuit.x(0)
    circuit.measure(0,0)
    counts=IDEAL.run(circuit,shots=32,seed_simulator=SEED).result().get_counts()
    write_json(ROOT/"logs/smoke.json",dict(circuit="X followed by Z-basis measurement",shots=32,counts=counts))
    assert counts=={"1":32}
    print("Environment smoke circuit:",counts)


if __name__=="__main__":
    run()
