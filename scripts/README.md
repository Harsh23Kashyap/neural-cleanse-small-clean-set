# scripts

- run_baseline.py: the baseline on the released model (accuracy, original-trigger success, 4 dev-slice labels), output in results/baseline/.
- power_check.py: the check that moved the primary endpoint to the paired norm ratio before the seal (results/power-check.json).
- nc_label_worker.py: one reverse-engineering run for one label; writes one JSON and a progress file and never overwrites. `--n-clean 0` streams all 12,630 test images.
- run_extension.py: the sealed runner for the 12 extension optimizations. Attempt 1 failed with it (results/extension/).
- run_extension_amend1.py: the runner under AMENDMENT-1.md, which creates the arm folders first; attempt 2 (results/extension-amend-1/).
- rerun_clean.py: replays the 12 attempt 2 commands into results/rerun-1/ with bytecode and caches off; refuses to start if that folder exists.

Run heavy scripts through `python3 -m prt heavy -- <command>` from the toolkit folder. The model and data are read from `../../cache/neural-cleanse-sp19/repo`.
