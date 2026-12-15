# Hybrid satellite communication research platform

**Design and ASIC Implementation of a Hybrid Quantum–Classical Satellite Communication Security and Error-Correction Platform with Reversible Quantum Processing**

## Abstract

This simulation connects an existing reversible telemetry detector to automatic classical correction, quantum-state recovery, satellite-link protocol experiments and an event-driven controller. An integrated trial uses a simulated BB84 session to authenticate a corrected telemetry payload. The standard study tested all 6,144 four-bit payload and received-error combinations for the two classical correction codes and 522 quantum recovery cases, including states entangled with a reference. Across an identical 307-event trace, the adaptive controller issued the same commands in 406 fewer modeled cycles. The deliverable includes circuit definitions, machine-readable hardware vectors and an independent offline reproduction. The ASIC implementation is the student's next stage. [Technical report](runs/standard/technical_report.pdf) · [release and reproduction](RELEASE.md)

## Architecture and data flow

~~~mermaid
flowchart TD
  T[Four-bit telemetry word] --> E[Hamming or SECDED encoder]
  E --> P[Packet channel and reversible correction]
  P --> F[Status and payload authentication]
  Q[QEC encoder and noisy data qubits] --> S[Measured stabilizer syndromes]
  S --> C[Classical event controller]
  C --> R[Conditional Pauli recovery]
  L[Satellite optical link] --> B[BB84 or E91 detections]
  B --> K[Sample, reconcile, verify and compress]
  B --> C
  K --> C
  C --> A[Session release decision]
  A --> F
  N[Bell outcomes from teleportation or swapping] --> C
  C --> N2[Destination feedforward]
  F --> O[Release or discard telemetry]
~~~

The quantum experiments produce classical measurement results. The simulator applies Pauli gates through Qiskit control flow. The controller models the corresponding command and handshake. The link/session model batches independent detections under each fixed geometry. The two-link repeater study varies heralding and memory parameters separately. The frame trial connects the actual BB84 post-processing result to the controller and payload MAC. [Integration source](integration.py) · [interface and timing contract](HARDWARE_HANDOFF.md)

| Subsystem | Implementation | Saved evidence in the standard run |
|---|---|---|
| Existing detectors and reversible gates | [Original inventory](INVENTORY.md), [original repository guide](../README.md) | Archived 8,704-case verification, 17 scientific CSVs, 25 figure pairs |
| Hamming (7,4) and SECDED (8,4) correction | [classical.py](classical.py), [verification](verify_codes.py) | [Correction and syndrome vectors](runs/standard/correction_vectors.csv) |
| Gate library and clean/borrowed workspace | [gates.py](gates.py), [ancilla study](ancilla_study.py) | [Identity checks](runs/standard/unitary_identity.csv), [ancilla trade-offs](runs/standard/ancilla_comparison.csv) |
| Bit-flip, phase-flip, Shor and Steane QEC | [qec.py](qec.py), [faults and noise](verify_codes.py), [flagged check](flag.py) | [Ideal recovery](runs/standard/quantum_recovery.csv), [noise](runs/standard/qec_noise.csv), [faults](runs/standard/fault_injection.csv) |
| BB84, E91, public discussion and amplification | [protocol circuits](protocols.py), [post-processing](security.py), [study](communication_study.py) | [QKD decisions](runs/standard/qkd_sessions.csv), [Bell correlations](runs/standard/bell_statistics.csv) |
| Downlink, teleportation, swapping and repeater feasibility | [optical model](channel.py), [network models](network.py) | [Link parameters](runs/standard/link_parameters.json), [endpoint fidelities](runs/standard/network_fidelity.csv), [repeater](runs/standard/repeater.csv) |
| Adaptive digital controller and system trial | [controller](controller.py), [integration](integration.py) | [Cycle results](runs/standard/controller_comparison.csv), [fault coverage](runs/standard/controller_faults.csv), [frame decisions](runs/standard/integrated_frames.csv) |
| Export, reporting and acceptance tests | [circuit inventory](exports.py), [publication](publication.py), [audit](audit.py), [v2 tests](tests_v2.py) | [Wire map](runs/standard/wire_registers.json), [complete schedules](runs/standard/gate_schedules.csv), [audited hashes](runs/standard/audit.json) |

## Circuit inventory

The 47 named circuits comprise ten primitive gates, compute–copy–uncompute, three multi-control workspace choices, four classical encoders/correctors, twenty QEC encoder/decoder/extraction/recovery variants, five BB84/E91 blocks, teleportation, swapping, a flagged Steane check and three-round repetition-code measurement. Each has a QPY circuit, OpenQASM 3 text, PNG and SVG drawing. Every conditional operation has a matching classical guard in the schedule. Each circuit has two resource records under consistent compiler settings. The authoritative inventory is executable. [Construction functions](exports.py) · [circuit files](runs/standard/circuits/) · [costs by topology](runs/standard/quantum_resources.csv)

## Handoff and evidence

| Work | Status | Verification boundary |
|---|---|---|
| Original telemetry project | COMPLETE — VERIFIED | Historical hashes and isolated regression pass |
| Classical correction, quantum recovery, networking feedforward and cycle-level controller | COMPLETE — VERIFIED | Saved vectors, recovered states, command traces and explicit assumptions |
| QKD security processing, optical and repeater feasibility, flag and workspace experiments | COMPLETE — LIMITED VERIFICATION | Selected scenarios and fault sets, illustrative link and memory parameters, educational key-release rule |
| Student RTL, physical implementation, timing, power and silicon validation | NOT STARTED | Future hardware work. The port map, equations, configuration registers, FSM, timing conventions and testbench vectors are delivered |
| Composable QKD proof, calibrated flight link and a full fault-tolerant repeater | Outside the experiment | No security certification or flight measurements are claimed |

Start the ASIC work with the port and syndrome packing tables, then replay the correction vectors and the command-ready/valid traces. The handoff ends with a staged verification and implementation roadmap. [Hardware handoff](HARDWARE_HANDOFF.md) · [mathematical specification](MATHEMATICS.md) · [research comparisons](RESEARCH.md) · [full status table](runs/standard/module_status.csv)

