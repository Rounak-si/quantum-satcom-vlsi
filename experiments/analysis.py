"""Exact channel probabilities and on-wire burst coverage from measured vectors."""
import csv
from collections import Counter
from .common import ROOT,PROCESSED,write_csv


def run():
    spectra, rates = [], []
    for code in ("parity","crc3","hamming74","grid2x2"):
        filename = "test_vectors.csv" if code=="parity" else f"{code}_vectors.csv"
        with (ROOT/"hardware_handoff"/filename).open() as f:
            masks = [r for r in csv.DictReader(f) if r["data"]=="0000" and int(r["weight"])]
        n = len(masks[0]["error_mask"])
        counts = Counter()
        for r in masks:
            span = len(r["error_mask"].strip("0"))
            counts[span,int(r["detected"])] += 1
        for span in range(1,n+1):
            spectra.append(dict(code=code,span=span,flagged=counts[span,1],missed=counts[span,0]))
        for p in (.001,.01,.05,.1,.5):
            miss = sum(p**int(r["weight"])*(1-p)**(n-int(r["weight"])) for r in masks if r["detected"]=="0")
            rates.append(dict(code=code,bit_error_probability=p,packet_width=n,
                              undetected_per_word=miss,undetected_given_corruption=miss/(1-(1-p)**n)))
    write_csv(PROCESSED/"burst_coverage.csv",spectra)
    write_csv(PROCESSED/"iid_channel.csv",rates)


if __name__ == "__main__":
    run()
