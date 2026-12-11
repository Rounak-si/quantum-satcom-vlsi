# Architecture selection for conventional hardware

| Use | Candidate | Contract and cost | Selection |
|---|---|---|---|
| First RTL core | W-bit even parity | One appended check, one XOR reduction at each end. All odd-weight masks flagged. Two-bit flips can escape. | Implement first. The minimal interface makes bus-order errors easy to isolate. |
| Portfolio design | Four-bit CRC-3 | Three appended checks, three parallel parity rows, one nonzero comparator at RX. All single and double flips on a seven-bit word flag, and all bursts with span at most three flag. | Implement second. Demonstrate polynomial division versus the equivalent parallel Boolean network. |
| Alternative specification | Hamming(7,4), detection only | Same packet length and distance as CRC-3. Position syndrome supports diagnosis if the one-error assumption is supplied. | Choose when a downstream consumer needs the single-error position. |
| Redundancy comparison | 2x2 row and column parity | Four appended checks. A one-bit change can be attributed to a row and column for data faults; a matching pair of check flips can mask a data flip. | Useful comparison for geometry and transmitted overhead. No need to implement before the CRC. |

For a portfolio comparison hold payload length, accepted input rate, terminal loads and target technology constant. Count transmitted check bits, number of XOR levels before and after factoring, reception-valid latency and all synthesis constraints. Later ASIC results will belong to the independently built RTL. The lower undetected fraction of the grid under uniform masks comes with a longer packet. Weight spectra, burst spans and modeled per-packet misses are in results/processed_data. Uniform-mask coverage cannot serve as a measured link error rate.

## Reversible alternatives

Sequential accumulation uses W CNOTs and no temporary scratch. Its CNOT count meets the connected-component lower bound for a target depending on all W independent data inputs. A borrowed balanced tree reduces pairs on data wires, copies the final parity to the target, then unwinds the tree. It restores every input and reduces logical depth for large powers of two. A clean-pair architecture accumulates pairs in new wires, XORs those into the target and reverses the pair computations. It consumes ceiling(W/2) clean scratch wires. A line sweep folds parity along adjacent data wires, writes the adjacent output and reverses the fold. This eliminates long-range gates under the stated line layout. Every architecture shares the same arbitrary-target XOR contract.

In conventional hardware the balanced XOR expression can fan out without restoring intermediate wires. Use the classical equation networks supplied in circuit_diagrams. Qiskit tree cleanup is necessary for that reversible interface. Its gate count does not prescribe how many cells the synthesizer should instantiate.

An advanced research claim would require stronger evidence than this benchmark. The fixed-output-placement study proposed in research/research_gaps.md is a next experiment. An additional production architecture is unwarranted until workload, link and physical constraints are specified.

## Measured selection evidence

| Four-bit payload | TX logical CNOTs | RX logical CNOTs | Check bits | Corruptions flagged / corrupted vectors |
|---|---:|---:|---:|---:|
| Parity | 4 | 5 | 1 | 256 / 496 |
| CRC-3 | 9 | 12 | 3 | 1792 / 2032 |
| Hamming(7,4) | 9 | 12 | 3 | 1792 / 2032 |
| Grid | 8 | 12 | 4 | 3840 / 4080 |

These denominators exclude the 16 clean cases per code. They give equal weight to each corrupted mask. At independent bit error probability 0.01 the exact per-packet undetected corruption probability from the measured spectrum is 0.0009703485 for parity and 0.00000679209301 for the seven-bit CRC. Such probabilities depend on independence and the tested frame lengths. For the CRC all 7 one-position bursts, 6 two-position bursts and 10 three-position-span bursts flagged. At span four, 4 of 16 patterns escaped. These counts are per payload and include interior zeros.

At 32 data bits, sequential parity achieves 32 CNOTs and depth 32 on an unrestricted graph. Borrowing the data wires gives 63 CNOTs and depth 11 with the same 33 qubits. Under the measured basic routing policy on the identity-layout chain, the neighbor sweep uses 63 two-qubit gates, compared with 3008 for the sequential star. This is evidence for specifying topology and routing policy whenever reporting an improvement.
