# Findings

Paper: Neural Cleanse: Identifying and Mitigating Backdoor Attacks in Neural Networks (IEEE S&P 2019), by Bolun Wang, Yuanshun Yao, Shawn Shan, Huiying Li, Bimal Viswanath, Haitao Zheng and Ben Y. Zhao. Code, released infected model and test data: github.com/bolunwang/backdoor at commit e8577747 (MIT).

Question: the paper assumes the defender holds "a set of correctly labeled samples" and gives no size. The released GTSRB example streams all 12,630 test images through the trigger optimization. Does the detection still single out the infected label when the defender holds only 100 clean images?

## Primary result

- With a 100-image clean pool, the reversed-trigger L1 norm went down for 5 of 5 uninfected labels. The median paired ratio (pool norm over full-set norm) is 0.768. The target registered before the run was at most 0.80. One-sided sign test: 0.031.
- Per label, full set to pool: label 0, 46.573 to 40.890 (ratio 0.878); label 6, 73.294 to 53.263 (0.727); label 14, 76.737 to 57.682 (0.752); label 25, 49.949 to 45.976 (0.920); label 31, 64.106 to 49.231 (0.768). Labels 0 and 25 (2 of 5) dropped by less than 20% on their own. The target applies to the median.
- Infected label 33: 11.769 to 11.204, ratio 0.952, inside the registered band of 0.75 to 1.25.
- Verdict under the outcome rule in PROTOCOL.md, sealed before the run: supported. Evidence label: actual local execution (results/extension-amend-1/analysis.json).
- This does not contradict the paper. With this one 100-image pool, label 33 stayed the only flagged label among the 6 labels tested.

## Control beside it

The control is the full arm. It runs the same 6 labels with the same seeds, so the starting mask and pattern match across arms, under the same 100-step cap, and streams all 12,630 test images, as the released example does.

| Measure | Full set (control) | 100-image pool |
|---|---|---|
| Median of the 5 uninfected norms | 64.106 | 49.231 |
| Label 33 norm | 11.769 | 11.204 |
| Separation (median uninfected norm over label 33 norm) | 5.45 | 4.39 |
| MAD of the 6 norms | 19.81 | 9.17 |
| Label 33 anomaly index, 6 labels | 2.28 | 3.97 |
| Labels flagged (index above 2, below the median) | 33 only | 33 only |
| Label 33 mask mass inside the true trigger box | 69.12% | 56.67% |
| Runs that hit the 100-step cap | 3 of 6 (labels 14, 31, 33) | 4 of 6 (labels 14, 25, 31, 33) |

The uninfected norms shrank as predicted, but detection in this cohort did not get worse. The spread of the uninfected norms shrank along with their median, so the anomaly index rose from 2.28 to 3.97 even though separation fell from 5.45 to 4.39.

Reversed-trigger success, pool arm, on held-out images (the 12,530 images outside the pool, less each target label's own images): 74.8% to 88.6% for the 5 uninfected labels and 94.4% for label 33. In the full arm the triggers were fitted on all test images and scored on that same set: 97.5% to 99.5% for all 6 labels. The two arms are scored on different image sets, so the gap between them is not a like-for-like comparison.

## What failed

- Attempt 1, the sealed runner: 12 of 12 workers exited with FileNotFoundError after 7.2 to 8.4 seconds each, before the first optimization step, because the runner never created the arm output folders. No norm, mask or success rate was produced. The record is kept in results/extension/. AMENDMENT-1.md was sealed before attempt 2. It changed only the runner: a new run folder with the arm folders created before any worker starts, a check of both seals, a refusal to overwrite, and a fuller run record. The worker, port, analysis, cohort, seeds, pool, step cap and outcome rule stayed the same. Attempt 2 ran once, and 12 of 12 workers exited 0.
- Mechanism check: the hypothesis said label 33's reversed trigger stays near the real 4 x 4 trigger. Its mask mass inside the trigger box fell from 69.12% to 56.67%, a drop of 12.45 points. PROTOCOL.md set no threshold for "near", so this is reported and not judged. The pool loosened the infected label's reversed trigger even though its norm barely moved.

## Checks on the result

- Separately implemented local validation (validate/validate_extension.py, using numpy and the standard library only, with nothing imported from src/ or scripts/): 143 of 143 checks passed, and 10 of 10 planted corruptions were rejected. From the raw outputs it recomputed the ratios, the median, the sign count, the 6-label MAD, the verdict, the PNG L1 norms and the trigger-box shares. It did not recompute reversed-trigger success, which needs model inference, or the optimization itself (results/extension-validation.json).
- Clean rerun in the same locked environment (not rebuilt, with bytecode and caches off): 12 of 12 norms came out identical, the verdict was supported both times, and the median was 0.768 both times (results/rerun.json). This shows the pipeline is deterministic on this laptop. It says nothing about spread across seeds.
- Baseline, run before the extension (the PyTorch port of the released code on the released model): clean accuracy 96.51% (12,189 of 12,630) against 96.51% in Table II; original-trigger success 97.40% (12,097 of 12,420) against 97.40%; label 33 PNG L1 norm 14.757 against 16.118 in the code's README and 14.71 in Fig. 6(b). All 5 tolerance items, written before the run, passed (BASELINE_FIDELITY.md).

## Limits

- Margin: the median ratio of 0.768 is 0.032 under the 0.80 target. Spread across seeds was not measured for any uninfected label. For label 33 on the full set, seed 1033 gave 14.757 (early stop at step 83) and seed 2033 gave 11.769 (stopped by the cap at step 100). The second is 20% below the first, which is the size of the effect tested. Pairing by seed gives both arms of a label the same starting mask and pattern. It does not remove this spread.
- Step cap: 7 of 12 optimizations ran to the 100-step cap, while the released settings use 1,000 steps. A capped norm may still have been falling, and the pool arm hit the cap more often (4 of 6 against 3 of 6).
- Scale: one released GTSRB model with one infected label and a white 4 x 4 trigger, 6 of its 43 labels, one 100-image pool (seed 7), and one run per label and arm. The anomaly indices are 6-label values and cannot be compared with the README's 43-label index of 3.65.
- Pipeline: a PyTorch CPU port of the released Keras code, not the original TensorFlow 1.10 stack. It matched the baseline items above.
- The license of the underlying GTSRB images was not verified.

## Not run

- The full 43-label scan at the released settings, so the README's median of 64.47, MAD of 13.24 and anomaly index of 3.65 are not reproduced. Per-label command, from the package folder: `environment/.venv/bin/python scripts/nc_label_worker.py --label <k> --seed <1000+k> --out results/full-scan/label_<k>.json`, run through `cd <workspace>/toolkit && python3 -m prt heavy -- <command>`.
- Other seeds, other pools, other pool sizes, and other step caps, including the released 1,000.
- A rerun in a freshly built environment. The clean rerun reused the locked venv.
- Reversed-trigger success recomputed through a separate inference path.
