"""Fail the final audit if an acceptance artifact is stale, incomplete or inconsistent."""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
import xml.etree.ElementTree as ET
import nbformat
from PIL import Image
from .common import RAW, ROOT, PROCESSED, write_json
from src.reference import expected


def read(path):
    with path.open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def run():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    acceptance={}
    proof={}
    for code,n in (("parity",5),("crc3",7),("hamming74",7),("grid2x2",8)):
        filename="test_vectors.csv" if code=="parity" else f"{code}_vectors.csv"
        path=ROOT/"hardware_handoff"/filename
        rows=read(path)
        keys=set()
        for row in rows:
            data,mask=row["data"],row["error_mask"]
            assert len(data)==4 and len(mask)==n and set(data+mask)<=set("01")
            oracle=expected(code,data,mask)
            assert tuple(row["expected_"+k] for k in ("tx","rx","syndrome"))==oracle
            assert tuple(row["observed_"+k] for k in ("tx","rx","syndrome"))==oracle
            assert int(row["detected"])==int("1" in oracle[2]) and row["passed"]=="True"
            keys.add((data,mask))
        assert len(keys)==len(rows)==16*(2**n)
        acceptance[code]=len(rows)
        proof[filename]=digest(path)
    truth=read(RAW/"gate_truth.csv")
    assert Counter(r["gate"] for r in truth)==dict(x=2,cx=4,ccx=8,cswap=8)
    assert all(r["expected"]==r["observed"] for r in truth)
    assert len(read(RAW/"generator_truth.csv"))==32
    assert all(r["passed"]=="True" for r in read(RAW/"generator_truth.csv"))
    larger=read(RAW/"larger_packets.csv")
    assert len(larger)==288 and all(r["passed"]=="True" for r in larger)
    basis=read(RAW/"linear_basis.csv")
    assert len(basis)==118 and all(r["passed"]=="True" for r in basis)
    arch=read(RAW/"architecture_checks.csv")
    assert all(r["expected"]==r["observed"] for r in arch)
    assert len(read(PROCESSED/"parity_resources.csv"))==48
    assert len(read(PROCESSED/"code_resources.csv"))==16
    assert len(read(RAW/"noise.csv"))==12
    pytest_xml=ET.parse(ROOT/"logs/pytest.xml")
    tests=list(pytest_xml.iter("testcase"))
    assert tests and not any(list(t.iter("failure")) or list(t.iter("error")) or list(t.iter("skipped")) for t in tests)
    hw=ROOT/"hardware_handoff"
    for name in ("architecture_specification","interface_specification","boolean_equations",
                 "timing_specification","architecture_comparison","verification_specification"):
        assert (hw/(name+".md")).stat().st_size>300
    assert len(read(hw/"gate_connections.csv"))==sum(2*sum(len(row) for row in code.rows)+code.checks for code in codes())
    for directory,count in ((ROOT/"diagrams",17),(hw/"circuit_diagrams",5),(ROOT/"results/plots",3)):
        png=list(directory.glob("*.png"))
        assert len(png)==count,(directory,len(png))
        for path in png:
            with Image.open(path) as im:
                im.verify()
            ET.parse(path.with_suffix(".svg"))
    notebook=nbformat.read(ROOT/"notebooks/inspect_results.ipynb",as_version=4)
    nbformat.validate(notebook)
    pdf=(ROOT/"documentation/technical_report.pdf").read_bytes()
    assert pdf.startswith(b"%PDF") and b"%%EOF" in pdf[-100:]
    assert len(read(ROOT/"research/comparison_matrix.csv"))>=15
    write_json(ROOT/"logs/audit.json",dict(vector_counts=acceptance,vector_sha256=proof,
        gate_rows=len(truth),generator_rows=32,larger_packet_trials=len(larger),
        larger_linear_basis=len(basis),variant_rows=len(arch),pytest_cases=len(tests),png_svg_pairs=25,
        pdf_bytes=len(pdf),seed=271828,status="PASS"))
    print("Acceptance audit passed:",acceptance,flush=True)


def codes():
    from src.linear_codes import parity,CRC3,HAMMING,GRID
    return parity(4),CRC3,HAMMING,GRID


if __name__=="__main__":
    run()
