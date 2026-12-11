# Reproducing the study

Use the interpreter and commands in README.md. The main entry point checks the original circuit, the dependency smoke test, every advanced code family, the conventional X/CNOT/Toffoli/Fredkin truth tables, recovered workspace, noise and the final artifact structure. Use python -m pip check to check installed dependency constraints. The logs are overwritten by a successful repeat of the same stage. Source control retains the delivery snapshot.

After python run_study.py, run python verify_repeat.py. This snapshots SHA-256 for each scientific CSV, reruns all measurement and analysis stages, and compares the complete file sets, including raw measurements, processed tables, and handoff vectors. logs/reproducibility.json records both hash dictionaries and differences. This checks repeated execution in the same locked environment. The full requirements lock also permits setup on another compatible machine. A second independent host was outside this study.

To execute the notebook with the active lab interpreter: python -m nbconvert --to notebook --execute --inplace notebooks/inspect_results.ipynb. The notebook reads existing CSVs and preserves binary strings. Files under logs/ and the measured diagrams provide evidence for the engineering series. PDF dates, plot metadata, JUnit elapsed times, and notebook execution times can change between reproductions. The comparison concerns scientific CSV contents.

For a new build compare logs/audit.json and the four vector hashes against the saved delivery Git revision. The Markdown and PDF report share one generator, experiments/report.py; photographs or synthetic terminal screenshots are unnecessary to substantiate a run. Actual stdout and measured records are available directly.

The inspect_report stage rasterizes every PDF page locally and checks section headings. logs/pdf_check.json records the page-level results. A temporary contact sheet permits visual review without modifying the report.
