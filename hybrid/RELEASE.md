# Local release and offline reproduction

The project contains two independently runnable studies. The historical branch is `master` at `9b0d340a1ee9b94deec0deb905057754a0e25891`. The hybrid study is on the local `hybrid-v2` branch. Read the [upgrade guide](README.md) for architecture and results and the [hardware specification](HARDWARE_HANDOFF.md) for the classical interfaces.

## Locations on this machine

| Item | Windows path |
|---|---|
| Desktop repository | `C:\Users\Rounak\Desktop\QUANTUM\satellite-telemetry-reversible-logic` |
| Working repository | `D:\QuantumTelemetryLab-Rounak\satellite-telemetry-reversible-logic` |
| Original generator | `C:\Users\Rounak\Desktop\QUANTUM\PARITY_GENERATOR.py` |
| Pre-upgrade backups and manifests | `D:\QuantumTelemetryLab-Rounak\preservation-v2-20261213` |
| Portable release | `D:\QuantumTelemetryLab-Rounak\offline-v2\hybrid-v2-release.zip` |
| Archive digest and entry verification | `D:\QuantumTelemetryLab-Rounak\offline-v2\release-verification.json` |
| Offline reproduction logs and regenerated results | `D:\QuantumTelemetryLab-Rounak\offline-v2` |
| Original installed simulator interpreter | `D:\QuantumTelemetryLab-Rounak\venv\Scripts\python.exe` |

## Run the existing installation

Use PowerShell. A fresh output directory keeps the delivered reference results available for comparison.

~~~powershell
Set-Location 'C:\Users\Rounak\Desktop\QUANTUM\satellite-telemetry-reversible-logic'
$studyPython = 'D:\QuantumTelemetryLab-Rounak\venv\Scripts\python.exe'
& $studyPython -B run_hybrid.py --profile standard --output-root '..\regenerated'
& $studyPython -B hybrid\verify_release.py --standard-results '..\regenerated\standard'
~~~

The runner validates historical file hashes, executes both test suites, regenerates the studies, exports the circuits and audits the figures, netlists, report and scientific data. A successful run writes `run_status.json` and `audit.json` to the profile directory. The per-stage times are in `timings_s.json`. [Delivered standard audit](runs/standard/audit.json) · [saved test output](runs/standard/tests.txt)

## Install from the portable ZIP on another Windows x64 machine

Keep the archive and its external verification record together. Compare the archive digest to the `archive_sha256` field in that record before extracting. Unpack onto a drive with several GB free. The archive includes the project and Git metadata, the original workspace files, a Windows x64 CPython 3.14.6 runtime with its license, all 119 wheels, and the verification evidence. The following commands assume the extracted folder contains `project`, `wheels` and `python314` directly inside it. Use an ordinary PowerShell session.

~~~powershell
Get-FileHash '.\hybrid-v2-release.zip' -Algorithm SHA256
Expand-Archive -LiteralPath '.\hybrid-v2-release.zip' -DestinationPath '.\hybrid-offline'
Set-Location '.\hybrid-offline'
$env:PIP_NO_INDEX = '1'
$env:PIP_DISABLE_PIP_VERSION_CHECK = '1'
$env:PYTHONNOUSERSITE = '1'
.\python314\python.exe -I -B project\hybrid\verify_release.py --wheels wheels
.\python314\python.exe -I -B -m venv .\study-env
.\study-env\Scripts\python.exe -m pip install --no-index --no-cache-dir --find-links .\wheels -r .\project\requirements-lock.txt
.\study-env\Scripts\python.exe -m pip check
.\study-env\Scripts\python.exe -B .\project\run_hybrid.py --profile standard --output-root .\regenerated
.\study-env\Scripts\python.exe -B .\project\hybrid\verify_release.py --standard-results .\regenerated\standard
~~~

The dependency lock and wheel hashes target the archived Windows x64 ABI. Other operating systems need compatible Python, Qiskit Aer and other platform-specific packages. Keep the runtime in place after creating its virtual environment. Recreate the environment if you move the extracted directory. All simulations, plots, documents and audits run locally. [Wheel digests](wheelhouse_sha256.json) · [independent reproduction record](offline_verification.json)

## Profiles and expected results

| Profile | Extra seeded pure inputs | Noisy QEC shots per point | Network shots per condition | Ideal QEC test cases |
|---|---:|---:|---:|---:|
| fast | 1 | 24 | 192 | 464 |
| standard | 2 | 128 | 1,024 | 522 |
| extended | 8 | 512 | 4,096 | 870 |

Each profile checks six Pauli eigenstates and one externally entangled input in addition to its extra pure inputs. Each includes 6,144 classical vectors, 47 circuit exports, two routing graphs per circuit and the same five optical scenarios. The seed is 314159. Detailed settings and units are in the model configuration and the mathematical specification. The standard reference has 28 passing tests, 24 scientific CSVs and minimum ideal recovery fidelity 0.9999999999999998. Runtime depends on CPU, available memory and disk. [Configuration](settings.json) · [mathematics](MATHEMATICS.md) · [per-stage times](runs/standard/timings_s.json)

For a custom experiment, change a working copy of the configuration and select a separate output root. The release comparison applies to the recorded standard settings. Execution times, PDF creation dates and metadata in graphical or QPY exports can vary between runs. The release check compares the complete scientific CSV file set and each file's SHA-256 digest.

In the isolated Windows environment, the recorded stage times summed to 52 seconds for fast, 62 seconds for standard and 75 seconds for extended, excluding installation and interpreter startup. Each profile passed all 28 regression tests and its artifact audit. The original study separately regenerated all 17 of its scientific CSVs byte-for-byte from the preserved working archive. [Offline verification](offline_verification.json)

## Historical reproduction

The original entry point is `run_study.py`. It writes at the original project paths. From the extracted kit root, use a separate copy of the archived working repository. Its saved audit lets you regenerate and compare the scientific datasets immediately.

~~~powershell
Expand-Archive -LiteralPath '.\preservation\working.zip' -DestinationPath '.\historical-run'
.\study-env\Scripts\python.exe -B .\historical-run\verify_repeat.py
~~~

To regenerate the original figures and report too, use `.\study-env\Scripts\python.exe -B .\historical-run\run_study.py`. The working archive contains exactly the original figure set. Six extra user-made figure copies are retained in the Desktop archive. The original branch is also available in the release Git history. [Regression transcript](baseline_regression.txt) · [baseline manifest](baseline_manifest.json)

## Troubleshooting

- **Missing or incompatible wheel.** Verify the wheel directory using the bundled Python before installing. Use the included Windows x64 interpreter and retain the original wheel filenames.
- **Baseline hash mismatch.** The error identifies the changed file. Compare it with the baseline manifest or the archived revision. Work on a separate checkout when intentionally modifying a historical file.
- **Failed experiment.** Inspect the named stage in `run_status.json`, its `failure_*.txt` traceback and `tests.txt`. Re-run with a new output directory to keep the failed evidence. A development export failure and its resolution are recorded in the [checkpoint](CHECKPOINT.md).
- **Different sample count or digest.** Check `configuration.json` for the profile, versions and seed. Keep input CSV binary strings as text so that their leading zeros survive spreadsheet import.
- **Output directory error.** Use an external path or a subdirectory of `hybrid/runs`. The runner protects immutable v1 evidence inside the repository.
- **Disk or temp-space error.** Place the environment, regeneration output and PowerShell session's `TEMP` and `TMP` directories on a volume with enough free space. Python assertions must be enabled. The commands above use the normal interpreter mode.

