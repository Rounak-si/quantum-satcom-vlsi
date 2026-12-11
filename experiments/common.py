import csv
import json
from pathlib import Path
from qiskit_aer import AerSimulator

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results/raw_data"
PROCESSED = ROOT / "results/processed_data"
SEED = 271828
IDEAL = AerSimulator(method="stabilizer", max_parallel_threads=1)


def write_csv(path, rows):
    rows = list(rows)
    with path.open("w", newline="", encoding="utf-8") as dest:
        writer = csv.DictWriter(dest, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def observations(circuits):
    """Exact basis outcomes; one shot per case is sufficient in this ideal circuit."""
    result = IDEAL.run(circuits, shots=1, seed_simulator=SEED).result()
    if not result.success:
        raise RuntimeError(result.status)
    return [next(iter(result.get_counts(i)))[::-1] for i in range(len(circuits))]
