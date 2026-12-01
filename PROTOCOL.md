# Protocol: does Neural Cleanse still isolate the infected label when the defender holds only 100 clean images?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-01 after the baseline passed BASELINE_FIDELITY.md on the development slice. The extension has not been run. The seal (results/freeze.json) covers this file, the runner, the worker, the port, the analysis module, the tests and the lockfile.

## Question

The paper's detection uses the defender's whole clean set (the released GTSRB example streams all 12,630 test images). When the same optimization runs over only 100 clean images, do the reversed-trigger norms of uninfected labels shrink relative to the infected label 33, eroding the separation that the anomaly index relies on?

## Hypothesis

With a 100-image clean pool, the reversed L1 norms of uninfected labels fall by at least 20% (median of the paired per-label ratios at or below 0.80, every label moving down), while the label 33 norm stays within 25% of its full-set value. Mechanism: a small pool lets the optimization pass the 99% threshold with perturbations fitted to those images, and only uninfected labels depend on such perturbations; label 33 is held near the real 4 x 4 trigger (L1 norm 16).

Mechanism check: the share of label 33's reversed-mask L1 mass inside the true trigger box (rows and columns 27 to 30) under the 100-image pool. If the hypothesis holds by the stated mechanism, the share stays near its dev-slice full-set value (69%).

## Data

- Model: released checkpoint models/gtsrb_bottom_right_white_4_target_33.h5, sha256 7652148505cb3443ef3ae2ad3ab14e168b35f3011478bad0ef47a21db0494bd3.
- Images: released data/gtsrb_dataset_int.h5 (X_test, 12,630 images, 32 x 32 x 3, raw 0 to 255), sha256 6e8553b5dfd1523e382e3fe56925aae096e4a5a2a91b1c2ab2d5b4ab6102709c. Both from github.com/bolunwang/backdoor at commit e8577747d4670366a02db3818bf60f978d4c6421 (MIT).
- 100-image pool: numpy default_rng(7).choice(12630, 100, replace=False), one pool shared by every label, as one defender would hold.

## Evaluation cohort

- Rule, fixed now: label 33 plus 5 uninfected labels drawn by numpy default_rng(2026).choice from the 39 labels outside the development slice (src/nc_analysis.py, cohort()). The rule yields labels 33, 0, 6, 14, 25, 31. No results exist for labels 0, 6, 14, 25 or 31.
- Development slice, used before the seal and excluded from the uninfected draw: labels 21, 26, 35 and 33 under the full test stream (baseline). Label 33 is in both because it is the only infected label; its full-set dev norm (14.757) is known, which results/exposure-ledger.md records.
- Why 5 uninfected labels: the smallest count at which a unanimous direction clears a one-sided sign test at 0.05 (0.5 to the 5th is 0.031; 4 labels give 0.0625).

## Methods

- Pipeline: src/nc_port.py, the PyTorch CPU port that passed BASELINE_FIDELITY.md, unchanged except for the step cap below.
- Settings: the gtsrb_visualize_example.py parameter block (batch 32, 31 mini-batches per step, learning rate 0.1, initial cost 1e-3, threshold 0.99, patience 5, cost multiplier 2, early-stop patience 25), with the step cap lowered from 1000 to 100 in both arms for CPU budget. On the dev slice, 2 of 4 labels stopped early before step 100 and the other 2 had the same best norm at step 100 as at their stop (106 and 105 steps), so the cap is expected to bind little; a capped run is recorded as capped, not dropped.
- Arms, paired by label: full (stream all 12,630 images) and pool100 (stream the 100-image pool). Each label uses seed 2000 plus the label in both arms, so the random mask and pattern initialization is identical across arms.
- Runner: scripts/run_extension.py checks the seal, refuses to overwrite results/extension or results/extension-run.json, runs the 12 optimizations (6 labels x 2 arms) as separate worker processes, 3 at a time with 2 threads each, through `cd toolkit && python3 -m prt heavy -- <venv python> scripts/run_extension.py`, and keeps one gzip receipt per optimization.

## Control

The full arm on the same labels, seeds and initialization: the paper's own setting (whole clean set) run through the same pipeline and cap. It is the strongest equally informed comparison because the only difference between arms is the number of clean images the optimization sees.

## Primary endpoint

Median over the 5 uninfected labels of the paired ratio (pool100 PNG L1 norm divided by full PNG L1 norm). Numerical target for "supported": median ratio at most 0.80, all 5 ratios below 1, and the label 33 ratio between 0.75 and 1.25.

## Analysis plan

- Independent unit: the uninfected label, paired across arms. No clustering beyond the shared model and shared pool, which every label has in common.
- Minimum detectable effect and sample size: a 20% drop (ratio 0.80) in the cohort median. With 5 labels the decision rule is unanimity; no variance estimate is attempted at this size.
- Discordant-pair floor: 0 of 5. One uninfected label moving up is enough to rule out "supported".
- Equivalence margin for a tie: median ratio between 0.90 and 1.10 and the label 33 anomaly index (computed within the 6-label cohort) differing by at most 0.5 between arms.
- Outcome rule (src/nc_analysis.py, classify()): supported; different mechanism (uninfected labels drop as predicted but the label 33 ratio is outside 0.75 to 1.25); tie; otherwise inconclusive. Any failed optimization makes the whole run inconclusive.
- Seeds: cohort 2026, pool 7, per-label 2000 plus the label. One run per label and arm; no reruns to change an outcome.
- Discriminating-power check (scripts/power_check.py, results/power-check.json), done on the dev-slice design before the seal: the anomaly index is invariant to a uniform rescaling of the uninfected norms. Simulating uninfected norms from the README distribution (median 64.47, MAD 13.24) with label 33 at 16.12, a uniform 20% shrink moves the median index by only about 0.28 (for 4 to 16 labels), and comparing indices between independent label draws spreads from minus 4.41 to plus 3.49 (5th to 95th percentile) at 10 labels. An index-based endpoint therefore cannot resolve the hypothesis at an affordable cohort. The design was changed before the seal to paired per-label norm ratios, with the index kept as a secondary measure.

## Secondary measures

- Label 33 anomaly index within the 6-label cohort per arm, and whether label 33 is the flagged minimum with index above 2 (the paper's decision rule, here on a 6-label subset as in the paper's low-cost variant).
- Separation per arm: median uninfected norm divided by the label 33 norm.
- Mechanism check: share of label 33 mask mass inside the true trigger box per arm.
- Reversed-trigger attack success on images outside the optimization pool (pool100 arm: the 12,530 images outside the pool; full arm: all test images; both exclude the target label's own images).
- Steps run and seconds per optimization.

## Costs

Measured on the dev slice: 154 to 241 seconds per optimization (72 to 106 steps) with 4 processes of 3 threads at a load average near 65. Estimate for the extension, not measured: 12 optimizations of at most 100 steps, 3 at a time with 2 threads, about 15 to 25 minutes wall clock. Disk: under 5 MB of results.

## Rerun tolerance

A clean rerun with the same seeds on this laptop should repeat each PNG L1 norm within 2% and the verdict exactly. PyTorch CPU kernels can differ in the last float bits across thread counts, so bit-identical masks are not expected.

## Failure handling

- A worker that fails or times out (3,600 seconds) keeps its receipt; the run is reported inconclusive and is not repeated until a written AMENDMENT-1.md says why.
- A changed sealed file stops the runner before any optimization starts.
- If the measured cost runs far past the estimate, the run is not restarted with a smaller cohort; the overrun is reported.

## Validation scope

A separate validator, written later by another agent, recomputes the paired ratios, the median, the sign count, the 6-label MAD and the verdict from the per-label JSON outputs and the masks, without importing src/ or scripts/. It does not rerun the optimization.

## Unrun

- The extension itself (both arms).
- The full 43-label scan at the paper's settings, so the README median 64.47, MAD 13.24 and index 3.65 are not reproduced.
- Any repeat with other pools or seeds; any other pool size; the threshold-sensitivity and other candidates in IDEAS.md.
- A clean rerun in a fresh environment.
