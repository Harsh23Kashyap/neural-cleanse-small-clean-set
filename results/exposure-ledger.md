# Exposure ledger

What was seen before the seal, so later readers can judge how blind the evaluation is.

| When (2026-12-01) | What was run or read | Labels or images seen | Results seen |
|---|---|---|---|
| Stage 1 to 3 reading | Paper, README reference output | all 43 labels in aggregate | README: median 64.47, MAD 13.24, index 3.65, label 33 at 16.12 |
| Preflight | Port check on the first 1,000 test images | images 0 to 999, full-set model outputs | accuracy 98.4%, trigger success 98.1% on that slice |
| Baseline (dev slice) | Full test stream, labels 33, 21, 26, 35, seeds 1033, 1021, 1026, 1035, cap 1000 steps | all 12,630 images as the optimization stream | PNG L1 norms 14.757 (33), 62.663 (21), 53.090 (26), 77.969 (35); per-step logs |
| Power check | Simulation from the README distribution only | none | index spread and shrink sensitivity, results/power-check.json |
| Cohort rule | default_rng(2026) draw from the 39 labels outside the dev slice | labels 0, 6, 14, 25, 31 chosen | none; no optimization has run on these labels |

Notes:

- Label 33 is in the dev slice and the evaluation cohort because it is the only infected label. Its full-set norm under seed 1033 is known; the evaluation uses seed 2033, and the pool100 arm has not been seen in any form.
- The 100-image pool (default_rng(7)) has not been used for any run before the seal.
- scripts/nc_label_worker.py gained the --max-steps option (default 1000, the paper's value) while the baseline workers were already running; the baseline used the 1000-step default, as its receipts record.
