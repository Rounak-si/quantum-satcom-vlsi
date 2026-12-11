# Building Towards Space Technology — engineering record

## Student progress before autonomous execution

Days 1–3 covered telemetry errors, reversible primitives and the five-qubit parity design. The student's Day 4 script encoded 1011 with X gates and four CNOTs. The preliminary setup attempt on 9 December 2026 reached a full C: disk before simulation. The predicted parity was documented at that point. No Day 4 result was backdated.

## 11 December 2026 — environment and first execution

Default CPython 3.14.6 lacked Qiskit. The original source and the copy in examples/day4_original.py had matching SHA-256 F3C054A0B7D94B5B9245EDFB4D7DE75DD0529835F7133EF74B8742917724ECE0. A dedicated environment on D: supplied Qiskit 2.6.3 and Aer 0.18.4. During an initial source write C: reached zero free space. Work continued in D:\QuantumTelemetryLab-Rounak\satellite-telemetry-reversible-logic. The original student source survived intact.

The one-qubit smoke circuit returned 32 ones. The preserved generator printed {'1': 1024}. logs/day4_stdout.txt is the actual captured output and circuit drawing. All 32 initial generator assignments produced the expected full five-bit output, including target initialized to one.

## 11 December 2026 — system verification

The full receiver measured a separate syndrome while preserving its received packet. Full TX and RX observations matched the reference on 512 parity, 2048 CRC, 2048 Hamming and 4096 grid cases. All four systems had 16 clean inputs and zero false alarms. All four had 240 missed corruptions across their respective exhaustive populations. They use different lengths, so the same count corresponds to different conditional miss fractions. The test oracle was required to predict missed corruptions too. The larger-width suite passed 288 seeded trials.

## 11 December 2026 — optimization, noise and handoff

At 32 data bits, the sequential generator used 32 logical CNOTs at depth 32. The borrowed tree used 63 at depth 11. For the specified initial layout and basic router on a line, the line sweep used 63 mapped two-qubit gates and the sequential design used 3008. This reflects a particular router and layout. The comparison supplies no universal hardware-speed claim. Six noise models were applied separately on a clean packet and a parity-flipped packet. Phase-only faults gave zero syndrome disagreement. CNOT depolarization gave 349 and 364 wrong syndromes out of 4096, respectively.

The handoff now identifies each input bit, every outgoing check and the independent receiver targets. It supplies a combinational contract and an optional registered timing proposal. The CRC-3 direction is supported by the verified one- and two-error coverage and by its compact Boolean mapping. No RTL or ASIC execution is included.

## Episode notes

Open with the student's hand trace of 1011 and then show the actual five-qubit output in logs/day4_stdout.txt. Animate the target toggles 0 to 1 to 1 to 0 to 1. Next show packet 10111 with mask 00001, followed by mask 11000. Use the exported figures and vectors so that both the detected and missed case appear on screen. Show the 32-bit logical depth and routed gate-count figures side by side. End with the CRC port table and the student choosing a conventional implementation. Attribute the original design and future RTL work to the student, and the automated quantum experiments, plots and documentation to the AI-assisted workstream. Keep simulation labels visible.

Future milestones belong to the subsequent independent conventional flow: build the parity core, consume the CSVs in a testbench, implement the CRC core and measure synthesized results. Any later claims about reliability or energy need an explicit workload, device and measurement protocol.

## Reproduction and release checks

An additional 118 origin/unit-vector tests exercised the complete linear payload/mask maps at 8, 16 and 32 data bits. A second execution reproduced all 17 scientific CSVs byte for byte. Pytest passed 13 cases and the artifact audit verified all 25 PNG/SVG pairs. The four notebook cells ran successfully against the saved datasets. All nine pages of the PDF were rendered and inspected. The report and numerical data came from local execution. Historical failures and limitations remain recorded above.
