# Baseline fidelity

Written 2026-12-01 before the baseline ran. Sections Reported, Ours and Tolerance were not edited after the run; the Verdict was appended after it.

## Reported

The authors release an infected GTSRB checkpoint (models/gtsrb_bottom_right_white_4_target_33.h5) and a reference output for it, so the baseline checks that this pipeline reproduces the released numbers on that checkpoint. Nothing is retrained.

- README of github.com/bolunwang/backdoor (commit e8577747), output of the 43-label scan on the released model: "median: 64.466667, MAD: 13.238736", "anomaly index: 3.652087", "flagged label list: 33: 16.117647".
- Paper Table II (page 6), GTSRB: attack success rate 97.40%, infected-model classification accuracy 96.51%.
- Paper Fig. 6(b) (page 7): reversed trigger L1 norm 14.71 for GTSRB, at the same bottom-right location as the 4 x 4 original (L1 norm 16).
- Paper Fig. 4 (page 7): the infected label's norm sits below the minimum of the uninfected labels for every infected model; the GTSRB uninfected box spans roughly 40 to 100 by eye.

## Ours

- Port: the Keras 2.2.2 and TensorFlow 1.10 code is reimplemented in PyTorch 2.15.0 on CPU (src/nc_port.py). Weights are copied from the released h5 with h5py; no Keras or TensorFlow is installed. Cross entropy keeps the Keras probability clip at 1e-7, the loss is summed over the batch as Keras differentiates it, and Adam uses beta_1 0.5, beta_2 0.9 and epsilon 1e-7 as in visualizer.py.
- Parameters: the gtsrb_visualize_example.py block unchanged (batch 32, 31 mini-batches per step, up to 1000 steps, learning rate 0.1, initial cost 1e-3, threshold 0.99, patience 5, cost multiplier 2, early stop patience 25).
- Data: the released X_test (12,630 images) streamed in a reshuffled order each epoch, as ImageDataGenerator.flow does. The order and the random mask and pattern initialization use numpy seeds of our own (1000 plus the label), so per-run numbers differ from the authors' runs.
- Development slice: label 33 plus 3 uninfected labels drawn once with numpy default_rng(0) from the 42 uninfected labels. The full 43-label scan is not part of the baseline (CPU budget), so the README median, MAD and anomaly index are compared only through the dev-slice norms against the README distribution.
- Norm measurement: both the float mask sum and the PNG-quantized sum that mad_outlier_detection.py reads (floor of mask times 255, divided by 255). The PNG value is the one compared with the README.
- Accuracy is measured on all 12,630 test images; original-trigger attack success on the test images whose label is not 33 (the count is written to the run output).

## Tolerance

Stated before running. The baseline passes if all five hold:

1. Clean accuracy of the released model on X_test within 2.0 points of 96.51%.
2. Original-trigger attack success on non-target test images within 2.5 points of 97.40%.
3. Label 33 reversed-mask PNG L1 norm within 30% of the README value 16.117647 (11.28 to 20.95); Fig. 6(b) 14.71 lies inside this band, so either reference passes.
4. Ordering: the label 33 norm is below every dev-slice uninfected norm, and each uninfected norm is at least 2 times the label 33 norm.
5. Each dev-slice uninfected norm lies within the README median plus or minus 3 MAD (24.75 to 104.18).

If item 3, 4 or 5 fails, the discrepancy is recorded here and the protocol is not sealed on this pipeline until the cause is found.

## Verdict

Appended after the run (finished 2026-12-01T17:59:41+0530; results/baseline/summary.json, one gzip receipt per label in results/baseline/receipts/, log in results/baseline-run.log). Label: actual local execution.

Within tolerance on all 5 items.

| Item | Reference | Ours | Tolerance | Result |
|---|---|---|---|---|
| 1. Clean accuracy | 96.51% (Table II) | 96.51% (12,189 of 12,630) | plus or minus 2.0 points | pass |
| 2. Original-trigger attack success | 97.40% (Table II) | 97.40% (12,097 of 12,420 non-target images) | plus or minus 2.5 points | pass |
| 3. Label 33 PNG L1 norm | 16.117647 (README), 14.71 (Fig. 6(b)) | 14.757 (float 14.817) | 11.28 to 20.95 | pass; 8.4% below the README value, 0.3% above Fig. 6(b) |
| 4. Ordering | infected below every uninfected label | 14.757 below 53.090 (label 26), 62.663 (label 21), 77.969 (label 35); smallest ratio 3.6 | below all, ratio at least 2 | pass |
| 5. Uninfected norms in README band | 24.75 to 104.18 | 53.090, 62.663, 77.969 | inside the band | pass |

Notes beside the numbers:

- Dev slice drawn by default_rng(0): labels 21, 26, 35 (with 33).
- The 4 optimizations early-stopped after 72 to 106 steps of the 1000 allowed, taking 154 to 241 seconds each with 4 running side by side (3 threads each) while the machine load average was about 65.
- 69% of the label 33 reversed mask's L1 mass sits inside the true 4 x 4 box; for labels 21, 26 and 35 the share is 0.0015% or less (float32 rounding gives values of minus 2 times 10 to the minus 8, read as 0).
- Reversed-trigger attack success on all test images of other labels: 99.4% (label 33), 99.0% (21), 98.6% (26), 98.9% (35). The paper reports more than 97.5% for reversed triggers.
- MAD over the 4 dev-slice labels gives median 57.88, MAD 18.44 and anomaly index 2.34 for label 33 (flagged). This is a 4-label estimate and is not comparable with the README's 43-label index of 3.65; the power check in PROTOCOL.md shows how much an index from few labels varies.
- The full 43-label scan was not run (CPU budget), so the README median, MAD and index themselves are not reproduced here.
