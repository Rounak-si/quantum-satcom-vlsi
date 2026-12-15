import csv
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree
import pymupdf
from PIL import Image
from qiskit import qpy
from .evidence import ROOT,SETTINGS,require,record
from .exports import inventory


def read(folder,name):
    with (folder/(name+".csv")).open(encoding="utf-8") as f: return list(csv.DictReader(f))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def baseline():
    manifest=json.loads((ROOT/"hybrid/baseline_manifest.json").read_text(encoding="utf-8"))
    for name,expected in manifest["files"].items():
        require(sha(ROOT/name)==expected,"legacy file changed: "+name)
    return len(manifest["files"])


def run(out):
    historic=baseline()
    profile=json.loads((out/"configuration.json").read_text(encoding="utf-8"))["profile"]
    cases=read(out,"quantum_recovery")
    nstates=7+SETTINGS["profiles"][profile]["random_states"]
    require(len(cases)==nstates*(4+4+28+22),"QEC cardinality")
    require(all(r["expected_syn"]==r["observed_syn"] and float(r["fidelity"])>1-1e-9 for r in cases),"QEC outputs")
    classical=read(out,"correction_vectors")
    require(len({(r["code"],r["data"],r["error"]) for r in classical})==6144,"classical cardinality")
    require(all(r["recovered"]=="1" for r in classical if int(r["weight"])<=1),"single correction")
    require(all(r["status"]=="uncorrectable" for r in classical if r["code"]=="SECDED84" and r["weight"]=="2"),"double detection")
    names=[name for name,*_ in inventory()]
    folder=out/"circuits"
    for name in names:
        with (folder/(name+".qpy")).open("rb") as f: require(len(qpy.load(f))==1,name)
        require((folder/(name+".qasm")).read_text(encoding="utf-8").startswith("OPENQASM 3"),name)
        with Image.open(folder/(name+".png")) as image: image.verify()
        ElementTree.parse(folder/(name+".svg"))
    require(len(read(out,"quantum_resources"))==2*len(names),"resource rows")
    require(len(read(out,"qkd_sessions"))==len(SETTINGS["scenarios"])*8,"QKD cases")
    require(len(read(out,"controller_faults"))==81,"controller fault coverage")
    with pymupdf.open(out/"technical_report.pdf") as pdf:
        pages=len(pdf)
        require(pages>=4 and all(len(p.get_text().strip())>80 for p in pdf),"PDF layout")
    tests=ElementTree.parse(out/"tests.xml").findall(".//testcase")
    require(len(tests)>=25 and all(not list(t) for t in tests),"pytest reports")
    data={p.name:sha(p) for p in sorted(out.glob("*.csv"))}
    record(out,"audit",dict(baseline_files=historic,exhaustive_classical=len(classical),qec_cases=len(cases),
        minimum_ideal_fidelity=min(float(r["fidelity"]) for r in cases),circuits=len(names),pdf_pages=pages,
        pytest_cases=len(tests),scientific_csv_sha256=data,status="PASS"))
