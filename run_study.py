"""Rebuild the evidence bundle from the selected Python interpreter."""
import argparse
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from time import perf_counter
import importlib.metadata as metadata

ROOT = Path(__file__).resolve().parent
STAGES = ["smoke","baseline","verification","resources","noise","analysis","figures","report","inspect_report","audit"]


def run_stage(label,args):
    start = perf_counter()
    proc = subprocess.run([sys.executable,*args],cwd=ROOT,capture_output=True,
                          encoding="utf-8",errors="replace")
    output = proc.stdout+proc.stderr
    (ROOT/"logs"/(label+".txt")).write_text(output,encoding="utf-8")
    print(f"{label}: exit {proc.returncode} in {perf_counter()-start:.1f}s",flush=True)
    if proc.returncode:
        print(output[-4000:],flush=True)
        raise SystemExit(proc.returncode)


def main():
    if not __debug__:
        raise SystemExit("Enable Python assertions for the research acceptance checks.")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stages",nargs="*",help="named stages or tests; default runs all in dependency order")
    selected=parser.parse_args().stages or ["smoke","baseline","tests",*STAGES[2:]]
    if set(selected)-set(STAGES)-{"tests"}:
        parser.error("unknown stage")
    os.environ.update(PYTHONUTF8="1",PYTHONIOENCODING="utf-8",MPLBACKEND="Agg",QISKIT_PARALLEL="FALSE")
    os.environ.setdefault("MPLCONFIGDIR",str(ROOT/".mplconfig"))
    versions={d.metadata["Name"]:d.version for d in metadata.distributions() if d.metadata["Name"]}
    record=dict(python=sys.version,platform=platform.platform(),architecture=platform.machine(),
                seed=271828,versions=versions)
    (ROOT/"logs/environment.json").write_text(json.dumps(record,indent=2,sort_keys=True),encoding="utf-8")
    lock=subprocess.check_output([sys.executable,"-m","pip","freeze"],text=True)
    (ROOT/"requirements-lock.txt").write_text(lock,encoding="utf-8")
    for stage in selected:
        if stage=="tests":
            run_stage(stage,["-m","pytest","-q","--junitxml=logs/pytest.xml"])
        else:
            run_stage(stage,["-m","experiments."+stage])


if __name__ == "__main__":
    main()
