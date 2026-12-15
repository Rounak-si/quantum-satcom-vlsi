# Design and ASIC Implementation of a Hybrid Quantum–Classical Satellite Communication Security and Error-Correction Platform with Reversible Quantum Processing

Technical report | Simulation and ASIC architecture handoff | Edition 2

## Abstract

The existing telemetry detector has been extended with automatic Hamming and SECDED recovery, four quantum error-correcting codes and an event-driven communication controller. Every one of 6,144 four-bit payload/error-mask cases was checked, including behavior beyond the classical guarantees. All 522 ideal supported quantum recovery cases preserved the intended state to numerical precision. The integrated demonstration uses measured samples to qualify a simulated key and authenticate a corrected telemetry payload. Physical hardware and ASIC measurements are subsequent work.

## Architecture

The telemetry path encodes a classical word, injects a packet mask, computes the syndrome, corrects supported errors and verifies a payload MAC. The quantum path prepares logical states or optical symbols, applies the selected channel, measures syndromes or bases and returns events. A classical controller dispatches recovery, accumulates sampled errors and releases a key only after authenticated host decisions. Networking experiments supply Bell outcomes to the same command vocabulary.

## Preserved evidence

The v1 commit 9b0d340 contains 8,704 detection vectors. All 131 tracked files were hashed. An isolated restore passed the historical audit and all 13 regression cases. Current source, datasets, netlists and the original 25 figure pairs remain available at their original paths. New evidence is contained under hybrid/.

## Correction and reversibility

The SECDED word appends overall even parity to ABCD p1 p2 p4. Nonzero Hamming address with odd overall parity selects one correction. Nonzero address with even parity signals an uncorrectable word. The reversible circuit retains the input, syndrome, decoded mask and corrected payload. It uncomputes temporary conjunctions. Hamming alone can miscorrect higher-weight errors.

| Code | Logical states/cases | Min. ideal fidelity |
| --- | --- | --- |
| bit | 36 | 1.000000000 |
| phase | 36 | 1.000000000 |
| shor | 252 | 1.000000000 |
| steane | 198 | 1.000000000 |

The Bell reference tests whether recovery preserves amplitudes and relative phase when the logical qubit is entangled with an external system. The bit/phase repetition codes target X/Z faults respectively. Shor and Steane target all single-qubit Paulis. Tests include all six Pauli eigenstates and seeded Haar-distributed pure inputs. Extraction uses reset, measurement and classical feedback; the unitary encoder and the compute-copy-uncompute blocks admit separate inverse checks.

## Fault envelope

The selected flag experiment checked 8 clean/fault locations around a single Steane X stabilizer. Every enumerated probe X fault that produced effective weight two raised the flag. The experiment supplies no full fault-tolerant recovery protocol. Repeated readout masks one deliberately toggled measurement in an ideal three-round majority. Post-recovery syndrome and decoded Bell fidelity are both recorded because residual physical errors can leave the decoded logical state intact.

## Resource and noise comparisons

| Steane / graph | Wires | Logical depth | Routed CX | Routed depth |
| --- | --- | --- | --- | --- |
| steane_reused / complete | 8 | 106 | 88 | 131 |
| steane_reused / line | 8 | 106 | 414 | 339 |
| steane_separate / complete | 13 | 76 | 88 | 91 |
| steane_separate / line | 13 | 76 | 434 | 273 |

One reusable probe minimizes this implementation's extraction wires. Six separate probes allow independent operations to overlap. The two columns of routing results use a fixed initial layout and a common basis. They count static operation sites in conditional circuits. A decoded branch executes only its matching recovery.

| AND3 design | Wires | CX sites | Correct / 2048 at lambda=.01 |
| --- | --- | --- | --- |
| direct | 4 | 14 | 1835 |
| clean | 5 | 18 | 1784 |
| borrowed | 5 | 24 | 1688 |

Direct, clean-work and borrowed-work circuits implement the same XOR into a target. The borrowed implementation accepts a dirty wire. No scratch is sufficient in the comparator gate library with decomposed multi-control gates. This finite comparison establishes no global routed-depth optimum.

![Measured logical fidelity and simulated BB84 output across conditions.](plots/channel_and_recovery.png)

Independent data X flips give repetition-code Bell infidelity 3p²−2p³ versus p for one bare qubit with ideal recovery. The gate-noise sweep instead inserts depolarization after each CX, including reference preparation when applicable. These models answer different questions.

## Satellite link and quantum protocols

| Protocol / link | Clicks | Sifted | Sample QBER | Output bits | Decision |
| --- | --- | --- | --- | --- | --- |
| bb84 / clear | 43803 | 21947 | 0.04% | 6718 | accepted |
| e91 / clear | 35045 | 5793 | 0.00% | 1037 | accepted |
| bb84 / hazy | 2100 | 1014 | 4.35% | 0 | budget |
| e91 / hazy | 1682 | 293 | 6.25% | 0 | bell_test |
| bb84 / bright | 6444 | 3213 | 46.82% | 0 | qber |
| e91 / bright | 5153 | 833 | 50.00% | 0 | bell_test |
| bb84 / rotated | 43804 | 21952 | 25.58% | 0 | qber |
| e91 / rotated | 35047 | 5866 | 25.24% | 0 | bell_test |
| bb84 / closed | 0 | 0 | — | 0 | insufficient_sift |
| e91 / closed | 0 | 0 | — | 0 | insufficient_sift |

Each scenario is an illustrative window with single-photon emissions, Gaussian diffraction, pointing jitter, atmospheric attenuation, efficiency and gated background counts. Coincident background clicks randomize the recorded outcome. The E91 local arm has efficiency 0.8. Finite detected events govern the visibility witness and key estimate.

## Noise versus interception

| Clear scenario | Sample QBER | CHSH S | Lower bound | Output bits |
| --- | --- | --- | --- | --- |
| bb84 / none | 0.04% | — | — | 6718 |
| bb84 / intercept | 24.24% | — | — | 0 |
| e91 / none | 0.00% | 2.803 | 2.612 | 1037 |
| e91 / intercept | 24.35% | 1.443 | 1.251 | 0 |

A deliberately rotated ordinary channel can produce a sample QBER near the intercept/resend value. A block-level statistic cannot identify an adversary by itself. The sifted sample, public bisection leakage, verification tag and simulated privacy compression are reported separately. The educational release rule is not a composable-security proof.

## Networking and event integration

Teleportation and entanglement swapping completed 20 feedforward conditions. Without the two classical measurement bits a receiver averages over Pauli-related branches. Correcting the selected branch recovers a pure or reference-entangled state. The uncorrected Bell overlap approaches one quarter. This explicitly models the classical-channel dependency.

| Memory T (s) | Link success | Pairs / s | Conditional fidelity |
| --- | --- | --- | --- |
| 0.01 | 0.05 | 8.52 | 0.393 |
| 0.1 | 0.05 | 8.15 | 0.763 |
| 1.0 | 0.05 | 8.32 | 0.935 |

The repeater model waits for two geometric heralds, degrades the first Werner pair in memory, attempts a 50% Bell measurement and charges feedback time. It is a separate two-link feasibility experiment.

| Controller policy | Identical events | Cycles | Cycles / event |
| --- | --- | --- | --- |
| fixed | 307 | 1611 | 5.248 |
| adaptive | 307 | 1205 | 3.925 |

The adaptive cycle model takes a short path on zero syndrome or nonsyndrome events. Backpressure and all command decisions are identical for the reference stream. Clock rate, cell area and switching power require the student's implementation. The frame demonstration exercised clean, single, double and triple corruption. Only the clean and single cases were released after status and MAC checks.

## Research interpretation

Reproducible syndrome-to-command and cost comparisons are the contribution. Established codes, BB84, E91, teleportation and swapping provide baselines. Measurements apply to the specified simulator, gate library and workloads. Quantum advantage, flight qualification and CMOS energy savings are unestablished.

## Handoff and independent reproduction

From the repository root, run python run_hybrid.py --profile standard. For offline installation use the archived Windows wheels and the locked versions in requirements-lock.txt. The profile also supports fast and extended sample counts. Every test, circuit check and artifact audit must succeed before completion is reported.

| Deliverable | Location |
| --- | --- |
| RTL ports, Boolean equations, state and timing | hybrid/HARDWARE_HANDOFF.md |
| Stabilizers, measurement order and recovery | hybrid/MATHEMATICS.md; syndrome_rom.csv |
| Gate schedules and figures | gate_schedules.csv; circuits/*.qpy, *.qasm, *.png, *.svg |
| Actual QKD and fault outcomes | qkd_sessions.csv; fault_injection.csv; qec_noise.csv |
| Historical SHA-256 and regression | hybrid/baseline_manifest.json; baseline_regression.txt |
| Offline audit and final backup | hybrid/RELEASE.md; hybrid/offline_verification.json |
| Primary literature and comparison | hybrid/RESEARCH.md |

## Acceptance scope

Controlled recovery fidelity and Boolean endpoint comparisons are verified under their specified assumptions. QKD security and satellite-link feasibility have limited verification. The register/handshake behavior is a software reference and synthesizable specification. A physical chip, certified QKD stack and practical fault-tolerant repeater are outside the completed experiments.

The detailed module status table is saved as module_status.csv. Simulation parameters, per-stage wall times, dependency versions and measured CSV hashes accompany the report.
