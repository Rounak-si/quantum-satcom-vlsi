"""Repeat the scientific stages and compare all CSV datasets byte for byte."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def evidence():
    groups = ("hardware_handoff/*.csv","results/raw_data/*.csv","results/processed_data/*.csv")
    return {p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
            for pattern in groups for p in sorted(ROOT.glob(pattern))}


def main():
    before = evidence()
    if not before or not (ROOT/"logs/audit.json").is_file():
        raise SystemExit("First run python run_study.py to generate and audit all artifacts.")
    subprocess.run([sys.executable,"run_study.py","smoke","baseline","tests","verification",
                    "resources","noise","analysis","audit"],cwd=ROOT,check=True)
    after = evidence()
    changed=sorted(key for key in set(before)|set(after) if before.get(key)!=after.get(key))
    report=dict(compared=len(after),changed=changed,seed=271828,before=before,after=after,
                status="PASS" if not changed else "FAIL")
    (ROOT/"logs/reproducibility.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    if changed:
        raise SystemExit("Reproducibility differences: "+", ".join(changed))
    print(f"{len(after)} CSV files reproduced byte for byte.")


if __name__=="__main__":
    main()
