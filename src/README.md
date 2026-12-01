# src

- nc_port.py: PyTorch CPU port of the released Neural Cleanse code (visualizer.py, the GTSRB example's parameters and mad_outlier_detection.py, commit e8577747, MIT notice in THIRD_PARTY_NOTICES.md). Loads the released Keras h5 model into a PyTorch copy of its architecture.
- nc_analysis.py: the cohort rule, the per-label seeds, the paired-ratio analysis and the outcome rule from PROTOCOL.md.

Both files are sealed in results/freeze.json. tests/test_nc.py covers them: `environment/.venv/bin/python -m pytest -q tests` from the package folder.
