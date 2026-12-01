# Feasibility

Checked 2026-12-01 on an Apple M4 Pro (14 cores, 48 GB), macOS, CPU only.

## Tools

- uv 0.11.31 (Homebrew), Python 3.12.13 (uv-managed), lockfile environment/uv.lock (sha256 6d38ba045e3f55689c0726deaad97b342834bf1a6984b1437a2c6a02f6614165).
- Pinned in environment/pyproject.toml: numpy 2.2.6, torch 2.15.0, pillow 11.3.0, scipy 1.15.3, pytest 8.3.3; h5py resolved to 3.16.0 and locked.
- No Keras or TensorFlow. The authors pin keras 2.2.2 and tensorflow-gpu 1.10.1 (Python 2.7 or 3.6), which have no wheels for this machine, so the reverse-engineering loop and the MAD test were ported to PyTorch (src/nc_port.py, MIT notice kept in THIRD_PARTY_NOTICES.md).

## Install commands used

```
cd environment
uv sync --python 3.12
```

The first sync took about 10 seconds because every wheel except h5py was already in the shared uv cache.

## Pinned inputs

| Input | Revision | sha256 |
|---|---|---|
| Code, github.com/bolunwang/backdoor | commit e8577747d4670366a02db3818bf60f978d4c6421 | not hashed as a tree |
| models/gtsrb_bottom_right_white_4_target_33.h5 | same commit | 7652148505cb3443ef3ae2ad3ab14e168b35f3011478bad0ef47a21db0494bd3 |
| data/gtsrb_dataset_int.h5 | same commit | 6e8553b5dfd1523e382e3fe56925aae096e4a5a2a91b1c2ab2d5b4ab6102709c |
| visualizer.py (ported) | same commit | 46b74154a42b3bd0e3e2d1e96f5c73bddde03fab95844718ee3526ee9f3eee72 |
| gtsrb_visualize_example.py (parameters ported) | same commit | 0379cfe1f22957c18e941318d38182e6781f526a3d0dae2cc0ec78e430072481 |
| mad_outlier_detection.py (ported) | same commit | ab4d3c12151df520d283da0f02f22210b5feee8fafd3eb6f990a441f815a60dd |

The inputs live in the shared cache at <workspace>/cache/neural-cleanse-sp19/repo/ and are read in place.

## Preflight

- The h5 holds a Keras 2.1.2 Sequential model: 6 Conv2D layers (32, 32, 64, 64, 128, 128 filters, 3 x 3, alternating same and valid padding), 3 max-pool layers, Dense 512, Dense 43, softmax. The PyTorch copy matches the weight shapes, and Keras's channels-last flatten order is kept.
- On the first 1,000 test images the port classifies 98.4% correctly, and the 4 x 4 white trigger sends 98.1% of that slice's non-target images to label 33.
- Full baseline results are in BASELINE_FIDELITY.md (all 5 tolerance items pass).
- Tests: `environment/.venv/bin/python -m pytest -q tests` gives 12 passed.
- Compute: one optimization took 154 to 241 seconds (72 to 106 steps) with 4 running side by side at a machine load average near 65, so a 43-label scan would cost roughly 43 x 200 seconds of process time; it is not part of this package.
- Disk: the environment adds the venv (torch is the bulk) under environment/.venv; results stay under 5 MB.
