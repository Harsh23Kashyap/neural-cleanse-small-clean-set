# tests

test_nc.py: 12 tests for src/nc_port.py, src/nc_analysis.py and scripts/run_extension.py. Some load the released model, so the inputs must be in `../../cache/neural-cleanse-sp19/repo`. From the package folder:

```
environment/.venv/bin/python -m pytest -q tests
```

Expected: `12 passed`, about 10 seconds on the laptop used.
