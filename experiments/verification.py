"""Exhaustively compare measured TX, RX and syndrome with independent oracles."""
from collections import Counter
from itertools import batched, product
from random import Random
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from src.channel_model import burst, independent, mask_at
from src.linear_codes import CRC3, GRID, HAMMING, parity
from src.reference import expected
from src.reversible_gates import gate_reference, primitive
from src.telemetry_system import prepare, telemetry
from .common import RAW, ROOT, PROCESSED, SEED, observations, write_csv


def verify_gates():
    rows = []
    sim = AerSimulator(method="statevector", max_parallel_threads=1)
    for name in ("x", "cx", "ccx", "cswap"):
        gate = primitive(name)
        n = gate.num_qubits
        for i in range(2**n):
            word = format(i, f"0{n}b")
            circuit = QuantumCircuit(n, n)
            prepare(circuit, word)
            circuit.compose(gate, inplace=True)
            circuit.measure(range(n), range(n))
            compiled = transpile(circuit, sim, optimization_level=0, seed_transpiler=SEED)
            counts = sim.run(compiled, shots=1, seed_simulator=SEED).result().get_counts()
            measured = next(iter(counts))[::-1]
            oracle = gate_reference(name, word)
            rows.append(dict(gate=name, input=word, expected=oracle, observed=measured))
            assert measured == oracle
    write_csv(RAW / "gate_truth.csv", rows)


def evaluate(code, cases):
    for batch in batched(cases, 64):
        circuits = [telemetry(code, data, mask) for data, mask in batch]
        for (data, mask), observed in zip(batch, observations(circuits), strict=True):
            n = code.length
            tx, rx, syn = expected(code.name, data, mask)
            measured = observed[:n], observed[n:2*n], observed[2*n:]
            yield dict(code=code.name, data=data, error_mask=mask, weight=mask.count("1"),
                       expected_tx=tx, observed_tx=measured[0], expected_rx=rx,
                       observed_rx=measured[1], expected_syndrome=syn,
                       observed_syndrome=measured[2], detected=int("1" in measured[2]),
                       passed=measured == (tx, rx, syn))


def exhaustive(code):
    cases = product((format(i,"04b") for i in range(16)),
                    (format(i,f"0{code.length}b") for i in range(2**code.length)))
    rows = list(evaluate(code,cases))
    filename = "test_vectors.csv" if code.name == "parity" else f"{code.name}_vectors.csv"
    write_csv(ROOT / "hardware_handoff" / filename, rows)
    assert len(rows) == 16 * 2**code.length and all(r["passed"] for r in rows)
    counts = Counter((r["weight"],r["detected"]) for r in rows)
    coverage = []
    for weight in range(code.length+1):
        hit, quiet = counts[weight,1], counts[weight,0]
        coverage.append(dict(code=code.name,packet_bits=code.length,weight=weight,
                             cases=hit+quiet,flagged=hit,quiet=quiet))
    hits = sum(r["detected"] for r in rows if r["weight"])
    summary = dict(code=code.name,cases=len(rows),passed=sum(r["passed"] for r in rows),
                   true_positive=hits,false_negative=len(rows)-16-hits,
                   true_negative=counts[0,0],false_positive=counts[0,1],
                   min_undetected_weight=min(r["weight"] for r in rows if r["weight"] and not r["detected"]))
    print(summary,flush=True)
    return coverage,summary


def large():
    rng = Random(SEED)
    all_rows = []
    for width in (8,16,32):
        n = width+1
        trials = []
        for i in range(96):
            data = format(rng.getrandbits(width),f"0{width}b")
            family = ("clean","single","double","burst","iid","uniform")[i%6]
            if family == "clean":
                mask = "0"*n
            elif family == "single":
                mask = mask_at(n,rng.randrange(n))
            elif family == "double":
                mask = mask_at(n,*rng.sample(range(n),2))
            elif family == "burst":
                span = rng.randint(1,n)
                mask = burst(n,rng.randrange(n-span+1),span)
            elif family == "iid":
                mask = independent(n,0.08,rng)
            else:
                mask = format(rng.getrandbits(n),f"0{n}b")
            trials.append((data,mask,family))
        rows = evaluate(parity(width),[(a,b) for a,b,_ in trials])
        for row,(_,_,family) in zip(rows,trials,strict=True):
            all_rows.append(dict(width=width,channel=family,**row))
    write_csv(RAW / "larger_packets.csv",all_rows)
    assert all(r["passed"] for r in all_rows)


def verify_linear_basis():
    """A linear map is fixed by its images of the coordinate vectors."""
    results = []
    for width in (8, 16, 32):
        nvars = 2 * width + 1  # payload and every independent packet-mask position
        words = [format(0, f"0{nvars}b")]
        words.extend(format(1 << k, f"0{nvars}b") for k in range(nvars))
        cases = [(word[:width], word[width:]) for word in words]
        for row in evaluate(parity(width), cases):
            results.append(dict(width=width, **row))
    write_csv(RAW / "linear_basis.csv", results)
    assert all(row["passed"] for row in results)


def run():
    verify_gates()
    coverage, summaries = [], []
    for code in (parity(4),CRC3,HAMMING,GRID):
        by_weight, totals = exhaustive(code)
        coverage.extend(by_weight)
        summaries.append(totals)
    write_csv(PROCESSED / "coverage.csv",coverage)
    write_csv(PROCESSED / "confusion.csv",summaries)
    large()
    verify_linear_basis()


if __name__ == "__main__":
    run()
