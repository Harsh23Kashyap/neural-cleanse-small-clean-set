# Environment

CPU-only setup for the PyTorch port of the Neural Cleanse GTSRB scan. Tested on macOS (Apple M4 Pro) on 2026-12-01.

## Fresh machine

1. Install uv (0.11.31 was used).
2. Fetch the inputs: `git clone https://github.com/bolunwang/backdoor` and check out commit e8577747d4670366a02db3818bf60f978d4c6421. Put the clone at `../../cache/neural-cleanse-sp19/repo` relative to the package folder, or edit the paths at the top of scripts/nc_label_worker.py and scripts/run_extension.py. Check the two sha256 values in FEASIBILITY.md.
3. Build the environment from the lockfile:

```
cd environment
uv sync --frozen --python 3.12
```

4. Run the tests from the package folder: `environment/.venv/bin/python -m pytest -q tests` (12 tests, about 10 seconds).

## What is pinned

- environment/pyproject.toml lists the direct pins (numpy 2.2.6, torch 2.15.0, pillow 11.3.0, scipy 1.15.3, pytest 8.3.3, h5py 3.12 or later).
- environment/uv.lock fixes every version and wheel hash, including h5py 3.16.0.
- No GPU, Keras or TensorFlow is needed. Heavy runs on the shared laptop go through `python3 -m prt heavy -- <command>` from the toolkit folder.
