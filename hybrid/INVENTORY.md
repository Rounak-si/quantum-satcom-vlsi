# Upgrade inventory and preservation checkpoint

Both original repositories point to 9b0d340a1ee9b94deec0deb905057754a0e25891. All 131 tracked files matched byte for byte before work began. The verified desktop.zip and working.zip and their per-file SHA-256 manifest are in D:\QuantumTelemetryLab-Rounak\preservation-v2-20261213. They contain Git history. The Desktop archive also contains the loose original generator, loose report and six untracked diagram copies. The historical source and reports are retained in place. The upgrade lives in hybrid/ on branch hybrid-v2.

| Previous material | Use in this upgrade |
|---|---|
| src/linear_codes.py, telemetry_system.py, reference.py | Existing systematic Hamming rows, transmitter, receiver, polynomial and grid oracles |
| src/reversible_gates.py and parity.py | Existing classical primitives and restored-workspace circuits |
| hardware_handoff, diagrams, research, results and logs | Immutable baseline data, packed-bit contract, literature and comparison evidence |
| examples/day4_original.py and the loose Desktop generator | Original source retained |
| Previously missing | Active Hamming/SECDED recovery, CSS quantum codes, quantum link protocols, networking and event controller |

The previous audit expects an exact count of figure files. Running it against all Desktop files counts six user copies. The verified restore of the tracked revision is the historical regression target. Current upgrade outputs belong under hybrid/runs/.
