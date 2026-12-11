# Reversible telemetry error detection

Quantum validation and implementation handoff for the independent project Design and VLSI Implementation of a Reversible-Logic-Based Satellite Telemetry Error Detection System with Quantum Circuit Validation.

## 1. Abstract

Local Qiskit Aer runs matched independent Boolean oracles on 8,704 four-bit payload and error-mask cases across four detectors. The parity chain passed all 512 cases and flagged 51.61% of uniformly enumerated corrupted packets. CRC-3 and Hamming each detect every single and double flip at this payload length. The handoff specifies a baseline parity core and a parallel CRC option for independent RTL development.

## 2. Introduction

A telemetry link delivers spacecraft measurements and status to a receiver. A packet-level check can flag a received word outside its codebook. This study treats the payload as four binary symbols and isolates this checking function from modulation, synchronization and forward error correction.

## 3. Problem statement

Build a reversible systematic encoder, retain the received packet while computing the syndrome and specify the same behavior on classical parallel buses. Compare only circuits with equivalent output contracts. Determine which corruptions are detectable and what workspace or routing each architecture requires.

![Figure 1. Payload, systematic check generation, channel mask and receiver.](../hardware_handoff/circuit_diagrams/system.png)

## 4. Literature review

Landauer (1961) analyzed physical erasure. Bennett (1973) explained reversible cleanup. Fredkin and Toffoli (1982) and Feynman (1985) supplied constructive models for reversible gates. Patel, Markov and Hayes (2003), Moore and Nilsson (1998), and Jiang et al. (2019) established a broader basis for CNOT synthesis and space-depth trade-offs.

Reversible parity and communications studies by Shukla et al. (2020), Galadima et al. (2023) and Kundu et al. (2025) predate this implementation. Hamming (1950) identifies distance and syndrome properties. Koopman and Chakravarty (2004) demonstrate that CRC polynomial choices depend on protected length. Grassl and Beth (1999) connect reversible shift registers with cyclic operations. Their quantum error-correction objective differs from this classical payload application.

CCSDS 132.0-B-3 section 4.1.6 defines a 16-bit frame-check procedure including a preset. CCSDS 131.0-B-6 concerns synchronization and channel coding. Noble (1994) provides an example of an end-to-end space telemetry simulator with a larger link stack. Our small CRC has its own parameters. The evidence matrix records access level, method, result, relevance and limitations for each publication.

## 5. Theoretical foundations

CNOT acts on binary values as (a,t) -> (a,t XOR a). Applying it twice restores t. The truth tables describe permutations whose linear extensions are unitary. Given zero target bits, a linear systematic map forms c=(d,Fd). With received error e, the checker computes s=H(c XOR e)=He because Hc=0 over GF(2). Therefore every kernel element of H is undetected. The number of ones in the lightest nonzero kernel element gives the minimum distance.

For single parity, H is one row of ones. Every odd-weight mask has syndrome 1. At five packet bits there are 16 odd masks, 15 nonzero even masks and one clean mask. A code's raw detection fraction depends on the mask distribution and the denominator.

## 6. Proposed architecture

TX computes each check row into an initialized output target. A testbench flips the selected packet positions. RX recomputes each check on the received data and XORs in the received check bit. Both the received data and check bits pass through. A classical comparison against zero produces the error flag. CRC-3 is MSB-first with polynomial 1011, zero preset and no reflection or final XOR. Hamming uses systematic ABCD,p1,p2,p4. The grid appends two row and two column checks.

## 7. Quantum circuit implementation

The original five-qubit experiment for 1011 measured parity one on all 1,024 shots. The complete baseline has six qubits. Four hold data, one holds P and one holds S. A preparing X sets a data qubit to one. A channel X later inverts a packet position. These operations have different experimental meanings.

![Figure 2. Integrated parity circuit for 1011 with the received parity position flipped. Final measurements include the packet and syndrome.](../diagrams/end_to_end.png)

## 8. Simulation methodology

CPython 3.14.6, Qiskit 2.6.3, and Qiskit Aer 0.18.4 ran locally. Seed 271828 controls the experiments. A deterministic stabilizer simulation uses one shot per exhaustive basis case. A receiver-side logical noise study uses density matrices and 4,096 shots. Quantum gate truth tables use a small statevector simulator. Each detector also has an independent classical oracle.

## 9. Functional verification

| Detector | Cases passed | Flagged corruption | Missed corruption | Clean quiet / false alarm | Distance |
| --- | --- | --- | --- | --- | --- |
| parity | 512 | 256 | 240 | 16 / 0 | 2 |
| crc3 | 2048 | 1792 | 240 | 16 / 0 | 3 |
| hamming74 | 2048 | 1792 | 240 | 16 / 0 | 3 |
| grid2x2 | 4096 | 3840 | 240 | 16 / 0 | 3 |

Each row includes all 16 payloads and every possible mask at that code's packet length. Outcomes include independent comparisons at both packet boundaries and for every syndrome bit. Each clean word is a true negative. A missed corruption is a false negative of the detector, even when the implementation exactly matches its specification. All 288 seeded larger-packet trials matched. An additional 118 zero and one-hot payload/mask inputs characterized the complete larger-width linear maps. The five-wire generator also matched all 32 inputs, including both starting target values.

![Figure 3. Fraction of corrupted words flagged, conditioned on flip count. The horizontal offsets separate overlapping symbols.](../results/plots/coverage.png)

CRC and Hamming are equivalent seven-bit, four-data-bit, distance-three codes up to coordinate permutation and a syndrome-basis change. Their weight spectra agree. Wire order can still change which contiguous bursts escape. The grid uses one more check bit and has distance three because a data flip accompanied by its two checks can escape.

## 10. Optimization methodology

Compare sequential target accumulation, balanced reduction on borrowed data wires with copy/uncompute, separate clean pair accumulators with cleanup, and a nearest-neighbor prefix sweep with reverse restoration. All preserve the original payload, accept either target value, and release all scratch. For a CNOT-only circuit, information from W data wires and the target must lie in one interaction component. Connecting W+1 initially distinct nodes requires at least W two-wire gates. Sequential accumulation meets that lower bound. With disjoint two-wire gates a light cone can at most double per layer, giving a depth lower bound ceiling(log2(W+1)).

The four-data-bit baseline has four logical CNOTs and depth four. A balanced borrowed tree at power-of-two W uses 2W-1 CNOTs and depth 2 log2(W)+1. A line sweep uses 2W-1 CNOTs and no nonlocal interactions in the specified layout. Extra pair accumulators are a workload-specific parallelism experiment. Their cleanup and target merge both cost gates.

| 32-bit generator | Qubits | Scratch | Logical CX | Logical depth | Line CX | Line depth |
| --- | --- | --- | --- | --- | --- | --- |
| sequential | 33 | 0 | 32 | 32 | 3008 | 280 |
| borrowed_tree | 33 | 0 | 63 | 11 | 2559 | 263 |
| clean_pairs | 49 | 16 | 80 | 20 | 7304 | 2622 |
| line_sweep | 33 | 0 | 63 | 63 | 63 | 63 |

![Figure 4. Logical depth and two-qubit gate count after fixed-layout basic routing.](../results/plots/scaling.png)

All-to-all and bidirectional-line routing use identical basis and optimization settings. Qiskit tracks physical output permutations. These finite comparisons give neither optimal placements nor conventional cell-delay estimates.

## 11. Experimental results

| Device-error model | Clean wrong / shots | Flipped P wrong / shots |
| --- | --- | --- |
| ideal | 0 / 4096 | 0 / 4096 |
| x_bit_flip | 0 / 4096 | 91 / 4096 |
| x_phase_flip | 0 / 4096 | 0 / 4096 |
| cx_depolarizing | 349 / 4096 | 364 / 4096 |
| readout | 77 / 4096 | 86 / 4096 |
| x_amplitude_damping | 0 / 4096 | 9 / 4096 |

![Figure 5. Syndrome disagreement with the intended channel mask. Error bars show 95% Wilson intervals.](../results/plots/noise.png)

All models use equal nominal strength 0.02 except ideal. Equal numerical strengths do not mean equal physical error probabilities. Gates are kept in the declared sequence. Phase flips on basis states do not affect these measurements. An X error during source preparation can alter a payload and its subsequently computed parity consistently. The code does not detect valid but unintended source words. Noise.csv includes actual final bit-string counts.

## 12. Comparative analysis

| Code | Payload / packet bits | Single/double coverage | Undetected per packet at p=0.01 |
| --- | --- | --- | --- |
| parity | 4 / 5 | all / none | 0.00097035 |
| crc3 | 4 / 7 | all / all | 6.7921e-06 |
| hamming74 | 4 / 7 | all / all | 6.7921e-06 |
| grid2x2 | 4 / 8 | all / all | 3.8524e-06 |

The last column weights measured masks by an independent Bernoulli channel. It is an exact consequence of that model. It is not a measurement of any satellite channel.

## 13. Hardware implementation handoff

Begin with the parameterized parity TX and RX. For a more substantial portfolio design use CRC-3: each output is a short XOR expression, and the receiver also requires a three-input nonzero reduction. The seven-bit Hamming detector is a useful alternative if a later design explicitly needs single-error location. A third research architecture is not justified as a novel result.

![Figure 6. Parallel CRC check equations. RX recomputes f using the received payload.](../hardware_handoff/circuit_diagrams/crc3_logic.png)

The handoff fixes bus packing, reset/valid behavior of an optional one-cycle wrapper, Boolean rows and the actual CNOT control-target sequence. Code and check bits are transmitted MSB first in the displayed word order. Optional pipeline registers must carry bypass data and valid across the same cut. CSVs provide both expected and observed outputs for a future RTL testbench.

## 14. Limitations

The inputs are classical basis states. Stabilizer simulation suffices for all end-to-end detectors. Gate counts, depth, QCA cell counts and ASIC PPA have different meanings. Channel masks exclude analog modulation, decoder residual correlation and radiation effects. Local noise strengths are illustrative. No physical processor, flight component, HDL, ASIC toolflow or measured power is part of these results.

## 15. Future work

Investigate mapped parity under fixed physical output locations, several routing seeds and more hardware graphs. For a mission-specific CRC, first define frame length, polynomial, preset, reflection and residual channel model. The student can compare independently synthesized unfactored and common-subexpression RTL under matched constraints.

## 16. Conclusion

The measured circuits realize the four specified linear detectors and preserve their received packets. The architecture and stimulus bundle allow independent conventional hardware development. The contribution is reproducible engineering and comparison of established methods.

## 17. References

The annotated review and comparison matrix record methods, access levels and scope. These links identify primary papers, standards or author copies.

- [Rolf Landauer (1961). Irreversibility and Heat Generation in the Computing Process. IBM Journal of Research and Development.](https://www.dna.caltech.edu/courses/cs191/paperscs191/landauer1961.pdf)

- [Charles H. Bennett (1973). Logical Reversibility of Computation. IBM Journal of Research and Development.](https://www.cs.princeton.edu/courses/archive/fall04/cos576/papers/bennett73.html)

- [Edward Fredkin and Tommaso Toffoli (1982). Conservative Logic. International Journal of Theoretical Physics.](https://www.cs.princeton.edu/courses/archive/fall06/cos576/papers/fredkin_toffoli82.pdf)

- [Richard P. Feynman (1985). Quantum Mechanical Computers. Optics News.](https://doi.org/10.1364/ON.11.2.000011)

- [Richard W. Hamming (1950). Error Detecting and Error Correcting Codes. Bell System Technical Journal.](https://doi.org/10.1002/j.1538-7305.1950.tb00463.x)

- [Ketan N. Patel and Igor L. Markov and John P. Hayes (2003). Efficient Synthesis of Linear Reversible Circuits. arXiv preprint quant-ph/0302002.](https://arxiv.org/abs/quant-ph/0302002)

- [Cristopher Moore and Martin Nilsson (1998). Some Notes on Parallel Quantum Computation. arXiv preprint quant-ph/9804034.](https://arxiv.org/abs/quant-ph/9804034)

- [Jiaqing Jiang and Xiaoming Sun and Shang-Hua Teng and Bujiao Wu and Kewen Wu and Jialin Zhang (2019). Optimal Space-Depth Trade-Off of CNOT Circuits in Quantum Logic Synthesis. arXiv:1907.05087, revised 2022.](https://arxiv.org/abs/1907.05087)

- [Philip Koopman and Tridib Chakravarty (2004). Cyclic Redundancy Code (CRC) Polynomial Selection For Embedded Networks. International Conference on Dependable Systems and Networks.](https://users.ece.cmu.edu/~koopman/roses/dsn04/koopman04_crc_poly_embedded.pdf)

- [Markus Grassl and Thomas Beth (1999). Cyclic Quantum Error-Correcting Codes and Quantum Shift Registers. arXiv preprint quant-ph/9910061.](https://arxiv.org/pdf/quant-ph/9910061)

- [Vandana Shukla and O. P. Singh and G. R. Mishra (2020). Optimized Even/Odd Parity Generator/Checker Circuits with Reversible Logic Approach. International Journal of Advanced Science and Technology.](https://sersc.org/journals/index.php/IJAST/article/view/30299)

- [B. Y. Galadima and G. S. M. Galadanci and S. M. Gana and A. Tijjani and M. Ibrahim (2023). QCA Based Design of Reversible Parity Generator and Parity Checker Circuits for Telecommunication. NIPES Journal of Science and Technology Research.](https://journals.nipes.org/index.php/njstr/article/view/669)

- [Arpita Kundu and Jadav Chandra Das and Bikash Debnath and Debashis De (2025). Parity generator-checker based nano communication network using reversible quantum majority voter. Nano Communication Networks.](https://doi.org/10.1016/j.nancom.2025.100594)

- [Bahijja Yahaya Galadima and Garba Shehu Musa Galadanci (2024). QCA-BASED design of reversible hamming code encoding, decoding and correcting circuits. International Journal of Basic and Applied Sciences.](https://www.sciencepubco.com/index.php/IJBAS/article/view/32777)

- [Deepa M and Augusta Sophy Beulet P (2025). Fault-tolerant MAC unit with enhanced reliability and power efficiency with reversible logic gates. Engineering Research Express.](https://doi.org/10.1088/2631-8695/ae275d)

- [Viveca K. Noble (1994). Error coding simulations in C. NASA/ASEE Summer Faculty Fellowship Program research reports.](https://ntrs.nasa.gov/citations/19950012583)

- [CCSDS (2021). TM Space Data Link Protocol. CCSDS 132.0-B-3.](https://ccsds.org/Pubs/132x0b3.pdf)

- [CCSDS (2026). TM Synchronization and Channel Coding. CCSDS 131.0-B-6, Issue 6.](https://ccsds.org/view/bluebooks/entry/4803/)

- [Gushu Li and Yufei Ding and Yuan Xie (2018). Tackling the Qubit Mapping Problem for NISQ-Era Quantum Devices. arXiv preprint 1809.02573.](https://arxiv.org/abs/1809.02573)

## 18. Appendices

Binary convention: q[0] is the leftmost displayed packet character and maps to the highest RTL packet bit. Reversing the count key once converts the single Qiskit classical register to project order. Syndrome 0 means no error was detected. All systematic check and syndrome targets initially contain zero.

| Artifact | Use |
| --- | --- |
| hardware_handoff/test_vectors.csv | 512 parity test cases; companion CRC, Hamming and grid tables use the same schema. |
| hardware_handoff/gate_connections.csv | Ordered CNOT controls, targets and wire names for every encoder and checker. |
| results/raw_data/architecture_checks.csv | Observed outputs and restored scratch across parity variants. |
| results/processed_data/burst_coverage.csv | All nonzero masks grouped by on-wire burst span. |
| research/comparison_matrix.csv | Publication metadata, access level, results and limitations. |
| logs/environment.json and requirements-lock.txt | Recorded runtime and installed package versions. |
| logs/pytest.xml and logs/audit.json | Regression tests and structural checks. |
| documentation/methodology.md | Detailed experimental operating conditions and interpretation. |
| README.md and run_study.py | Clean setup, execution and artifact regeneration. |

The student supplied the original Day 4 generator. The quantum experiments, literature synthesis, data analysis and documentation are AI-assisted. Subsequent HDL, verification, synthesis and physical design are reserved for the student.
