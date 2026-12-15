"""Rebuild the versioned hybrid study without writing to the v1 evidence paths."""
import argparse
from datetime import datetime,timezone
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import traceback

ROOT=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile",choices=("fast","standard","extended"),default="standard")
    parser.add_argument("--output-root",type=Path,default=ROOT/"hybrid/runs")
    args=parser.parse_args()
    if not __debug__: raise RuntimeError("Python assertions must be enabled")
    out=(args.output_root/args.profile).resolve()
    if out.is_relative_to(ROOT) and not out.is_relative_to(ROOT/"hybrid/runs"):
        raise ValueError("use hybrid/runs or a separate output tree")
    out.mkdir(parents=True,exist_ok=True)
    os.environ.update(PYTHONUTF8="1",PYTHONIOENCODING="utf-8",MPLBACKEND="Agg",QISKIT_PARALLEL="FALSE",
                      OMP_NUM_THREADS="1",RAYON_NUM_THREADS="1",QISKIT_SABRE_ALL_THREADS="FALSE")
    os.environ.setdefault("MPLCONFIGDIR",str(out/".mplconfig"))
    from hybrid.evidence import record,SETTINGS
    from hybrid import verify_codes,ancilla_study,communication_study,network,flag,integration,exports,publication,audit
    record(out,"configuration",dict(profile=args.profile,settings=SETTINGS,python=sys.version,
        platform=platform.platform(),versions={k:version(k) for k in ("qiskit","qiskit-aer","numpy","scipy",
        "matplotlib","reportlab","pytest","dulwich")},threads=1))
    def regression():
        cmd=[sys.executable,"-B","-m","pytest","-p","no:cacheprovider","-q","tests","hybrid/tests_v2.py",
             "--junitxml="+str(out/"tests.xml")]
        r=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True,encoding="utf-8",errors="replace")
        (out/"tests.txt").write_text(r.stdout+r.stderr,encoding="utf-8")
        r.check_returncode()
    stages=[
        ("preservation",lambda:audit.baseline()),("regressions",regression),
        ("classical",lambda:verify_codes.classical_trials(out)),("qec",lambda:verify_codes.quantum_trials(out,args.profile)),
        ("faults",lambda:verify_codes.faults(out,args.profile)),("flag",lambda:flag.run(out)),
        ("ancillas",lambda:ancilla_study.run(out,args.profile)),
        ("communication",lambda:communication_study.run(out,args.profile)),
        ("network",lambda:network.trials(out,args.profile)),("integration",lambda:integration.run(out)),
        ("exports",lambda:exports.run(out,args.profile)),("publication",lambda:publication.run(out)),
        ("audit",lambda:audit.run(out))]
    times={}
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    record(out,"run_status",dict(status="IN PROGRESS",started=stamp))
    for name,job in stages:
        start=time.perf_counter()
        try: job()
        except Exception:
            failure=out/f"failure_{stamp}_{name}.txt"
            failure.write_text(traceback.format_exc(),encoding="utf-8")
            record(out,"run_status",dict(status="BLOCKED",stage=name,log=failure.name))
            raise
        times[name]=time.perf_counter()-start
        record(out,"timings_s",times)
        print(f"{name} passed in {times[name]:.2f} s",flush=True)
    record(out,"run_status",dict(status="COMPLETE — VERIFIED",scope="profile execution and artifact checks",started=stamp))


if __name__=="__main__":
    main()
