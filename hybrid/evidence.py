"""Portable, deterministic outputs. Timings are recorded separately from scientific CSVs."""
import csv
import json
from pathlib import Path
from qiskit_aer import AerSimulator

ROOT=Path(__file__).resolve().parents[1]
SETTINGS=json.loads((ROOT/"hybrid/settings.json").read_text(encoding="utf-8"))
SEED=SETTINGS["seed"]
IDEAL=AerSimulator(method="statevector",max_parallel_threads=1)


def table(folder,name,rows):
    rows=list(rows)
    if not rows: raise ValueError(f"empty dataset: {name}")
    with (folder/(name+".csv")).open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return rows


def record(folder,name,value):
    (folder/(name+".json")).write_text(json.dumps(value,indent=2,sort_keys=True)+"\n",encoding="utf-8")


def require(ok,message):
    if not ok: raise AssertionError(message)
