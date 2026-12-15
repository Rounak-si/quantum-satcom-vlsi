# Reversible telemetry error detection

Quantum-circuit validation and architecture handoff for the independent project **Design and VLSI Implementation of a Reversible-Logic-Based Satellite Telemetry Error Detection System with Quantum Circuit Validation**. The deliverable here is the quantum/reversible workstream. The student owns subsequent RTL-to-GDSII implementation.

## Start here

1. Read the [hardware architecture](hardware_handoff/architecture_specification.md), [port definitions](hardware_handoff/interface_specification.md), [Boolean equations](hardware_handoff/boolean_equations.md) and [timing contract](hardware_handoff/timing_specification.md).
2. Use the [verification specification](hardware_handoff/verification_specification.md) and [baseline RTL vectors](hardware_handoff/test_vectors.csv). CRC, Hamming and grid vector files sit alongside them. Open binary fields as strings to preserve leading zeroes.
3. See the [technical report](documentation/technical_report.pdf), [Markdown edition](documentation/technical_report.md), [architecture comparison](hardware_handoff/architecture_comparison.md), [literature matrix](research/comparison_matrix.csv) and [chronological log](logs/engineering_log.md).

## Reproduce

Use 64-bit Windows CPython 3.14.6 for the recorded lockfile. From this repository, in PowerShell:

~~~powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe run_study.py
~~~

On this machine the installed interpreter is D:\QuantumTelemetryLab-Rounak\venv\Scripts\python.exe and the complete repository is beside the venv. The Desktop project contains the deliverable copy. The environment can be reused directly from either copy:

~~~powershell
Set-Location 'D:\QuantumTelemetryLab-Rounak\satellite-telemetry-reversible-logic'
& 'D:\QuantumTelemetryLab-Rounak\venv\Scripts\python.exe' run_study.py
~~~

To repeat and hash-compare the scientific datasets, run python verify_repeat.py after a successful full run. See [reproduction checks](documentation/reproduction_checks.md) and [the recorded hash comparison](logs/reproducibility.json). The notebook contains outputs from a local executed kernel.

Use a volume with room for temporary package downloads, the environment and the outputs. The shorter requirements.txt pins direct dependencies. requirements-lock.txt records the full installed environment. A copied venv may contain absolute paths, so recreate it on a new machine. Individual stages can be rerun, for example python run_study.py baseline or python run_study.py verification resources noise analysis figures report audit. Run from source using a normal Python interpreter with assertions enabled. No provider account, API token or cloud service is needed.

## Repository guide

| Path | Contents |
|---|---|
| examples/day4_original.py | Byte-identical copy of the student's preliminary circuit |
| src | Reversible gates, parity variants, code row definitions, independent classical references, TX/channel/RX |
| experiments | Aer experiments, deterministic routing comparisons, analysis, plotting and reporting |
| tests | Pytest regression cases; exhaustive experimental assertions also run inside the study stages |
| research | Annotated literature review, bibliography, evidence matrix and research questions |
| hardware_handoff | Interfaces, diagrams, equations, schedules and verified binary test vectors |
| results | Raw measurements, processed statistics and plots |
| diagrams | Circuit drawings generated from the Qiskit objects |
| documentation | Report and method notes |
| logs | Actual baseline output, stage outputs, environment, JUnit test report and audit |
| notebooks | Interactive inspection of saved results |

A positive syndrome flag means that the received word fails a check. A zero flag admits clean words and undetectable corruption. The program tests classical payloads prepared as computational-basis states. All quantum results here come from local simulation.

For provenance see [the execution checkpoint](CHECKPOINT.md), [runtime](logs/environment.json), [acceptance audit](logs/audit.json) and [PDF audit](logs/pdf_check.json). Both the working and delivered repositories are local. No remote publication was performed. 




made by Rounak