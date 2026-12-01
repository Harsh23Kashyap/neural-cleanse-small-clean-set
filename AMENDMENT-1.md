# Amendment 1: create the arm output folders before the workers start

Written 2026-12-01 after attempt 1 failed and before attempt 2 started. PROTOCOL.md and every file under results/freeze.json are unchanged.

## What failed

- Attempt 1 ran the sealed command `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py` from 2026-12-01T18:06:40+0530 to 18:07:15+0530. The seal check passed first.
- 12 of 12 worker calls exited with code 1 after 7.2 to 8.4 seconds each. Every stderr ends in `FileNotFoundError` for `results/extension/<arm>/label_<k>.progress.jsonl`.
- Cause: scripts/run_extension.py creates `results/extension/receipts` but not `results/extension/full` or `results/extension/pool100`. The worker appends its first progress line through `prt.integrity.append_progress`, which opens the file in append mode and does not create missing folders. Only the final result write (`open_new`) creates folders, and the worker never got that far. The sealed runner fails this way on every run, whatever the data.
- No outcome was seen: no worker wrote a progress line, a norm, a mask or an attack-success value, and every stdout is empty. The runner recorded the attempt as inconclusive with the reason "failed runs".

## What attempt 1 left, all kept

- results/extension/receipts/ (12 gzip receipts), results/extension/analysis.json, results/extension-run.log.
- The runner's own record, copied byte for byte to results/extension/extension-run.as-written.json (sha256 982e6d6f06e11d408fb343d048b808dd57e397231887a5db452c51ec822f2c59) before results/extension-run.json is rewritten in the stage record format at the end of attempt 2, with both attempts listed.

## Correction

- New runner scripts/run_extension_amend1.py. It imports the sealed scripts/run_extension.py for the venv python, worker, model and data paths, and the sealed src/nc_analysis.py for the cohort, arms, seeds, pool seed, step cap and analysis.
- Differences from the sealed runner, and nothing else:
  1. Run directory results/extension-amend-1/ instead of results/extension/.
  2. It creates results/extension-amend-1/full and results/extension-amend-1/pool100 before any worker starts.
  3. Preflight checks results/freeze.json and this amendment's seal results/freeze-amendment-1.json, and refuses to run if results/extension-amend-1 exists.
  4. Its run record goes to results/extension-amend-1/run.json (results/extension-run.json holds attempt 1) and adds start time, finish time and the receipt count.
- Unchanged: the worker, the port, the analysis module, cohort 33, 0, 6, 14, 25, 31, seeds 2000 plus the label, the 100-image pool from seed 7, the 100-step cap, 3 workers at a time with 2 threads each, the 3,600-second timeout, the primary endpoint, its numerical target and the outcome rule.
- Command: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension_amend1.py`
- Attempt 2 runs once. Its result is reported as it comes out, including a missed target or a failure, and a failure there is not rerun without an AMENDMENT-2.md.
