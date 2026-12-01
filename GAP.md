# Gap

Paper: Neural Cleanse (Wang et al., IEEE S&P 2019). Quick depth: built from the pages read in full (1, 4, 5, 6, 7) and the released code.

## Demonstrated

- On 6 infected models (MNIST, GTSRB, YouTube Face, PubFig, Trojan Square, Trojan Watermark), the label whose reversed trigger has the smallest L1 norm has an anomaly index above 3, and all 6 clean models stay below 2 (Fig. 3, page 7). For GTSRB the infected label's norm sits below every uninfected label's norm (Fig. 4).
- Data: the trigger optimization runs over clean images X that "comes from the clean dataset user has access to" (Section IV, page 5). The released GTSRB example streams the full released test set, 12,630 images.
- Assumptions stated in the paper: one infected label per model in the main evaluation, a small trigger (about 1% of the image for GTSRB, a 4 x 4 white square), white-box access, and "a set of correctly labeled samples" held by the defender (Section III).

## Reproducible here

- The released infected checkpoint, the released test data and the README reference output (median 64.466667, MAD 13.238736, anomaly index 3.652087, label 33 flagged at 16.117647) are all local, sha256 pinned in FEASIBILITY.md.
- A PyTorch CPU port loads the released weights; on the first 1,000 test images it classifies 98.4% correctly and the original trigger sends 98.1% of the non-target images in that slice to label 33 (preflight, FEASIBILITY.md).
- Cost limit: one optimization step (31 batches of 32) takes about 2.5 seconds on this laptop with 4 labels running side by side (baseline progress logs), so a full 43-label scan at the paper's settings is not affordable inside the package budget. Label subsets are, and the paper itself estimates MAD from a random label subset in its low-cost variant (Section IV).

## Weakness

- The paper never varies how many clean images the defender holds. Every detection number comes from the full clean set, so it is unknown whether the outlier survives when the defender has, say, 100 labeled images, which is the realistic case for a user who downloads a model.
- Mechanism for concern: with few images, the optimization can satisfy the 99% attack threshold with perturbations fitted to those specific images, which should shrink the reversed norms of uninfected labels. The infected label's norm is held up by the real 4 x 4 trigger (L1 norm 16). If clean-label norms fall toward 16, the anomaly index falls below 2 and detection fails without any adaptive attacker.
- Smaller gaps seen in the reading: footnote 1 says detection is "not sensitive" to the 99% threshold with no figure behind it; the README value for label 33 (16.12) and Fig. 6(b) (14.71) disagree.

## Prior work

- Not searched at quick depth. In the reading, the closest is the paper's own low-cost detection (Section IV, page 5), which reduces the number of labels optimized and keeps the full clean set; it does not vary the clean-set size.

## Outcomes

- Useful: paired norm ratios (100-image pool against the full set, same labels and seeds) for 5 uninfected labels and label 33, with the label 33 anomaly index in each arm, whichever way they go.
- Tie: uninfected norms move by 10% or less (median paired ratio 0.90 to 1.10) and the label 33 index stays within 0.5 of control (PROTOCOL.md).
- Failure: the port does not pass BASELINE_FIDELITY.md, or the sealed runs exceed their cost cap; either is reported as inconclusive, never as a result.
