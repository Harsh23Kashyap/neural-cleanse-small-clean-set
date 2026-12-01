# Ideas

Quick depth: 3 candidates, no literature search.

## Candidates

1. Clean-image budget. Rerun the label scan with the defender holding only 100 clean test images and compare the label 33 anomaly index with the full-set control on the same labels and seeds. Mechanism: fitting to few images shrinks the uninfected labels' reversed norms while the real trigger bounds the infected label's norm near 16. Cost: 2 arms over a label subset.
2. Threshold sensitivity. Rerun at attack-success thresholds 0.90 and 0.95 against 0.99 to test footnote 1 ("not sensitive"). Mechanism: a lower threshold lets every label stop at a smaller mask, and the question is whether all norms shrink in proportion. Cost: 3 arms over a label subset.
3. Reversed-trigger location check. Measure the share of each reversed mask's L1 mass inside the true 4 x 4 box (rows and columns 27 to 30) for label 33 against uninfected labels, as a mechanism check for Fig. 6(b). Cost: free once masks exist, so it rides along as a secondary measure.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: Neural Cleanse itself, whose low-cost detection (Section IV, page 5) cuts the number of labels optimized but keeps the clean set fixed. No claim of novelty is made for candidate 1.

## Chosen hypothesis

Candidate 1, with candidate 3 as its mechanism check.

- Hypothesis: with a 100-image clean pool, the reversed L1 norms of uninfected labels fall by at least 20% (median of paired per-label ratios at or below 0.80, every label moving down), while the label 33 norm changes by less than 25%.
- Changed before the seal: the first draft also predicted an anomaly index drop of at least 1.0. The power check (results/power-check.json) shows the index barely moves under a uniform shrink of uninfected norms (about 0.28 for a 20% shrink), so the index became a secondary measure and the paired norm ratio the primary endpoint.
- Outcomes that can be told apart:
  - Supported: median ratio at or below 0.80, all 5 uninfected labels down, label 33 ratio between 0.75 and 1.25.
  - Tie (detection is insensitive to the budget): median ratio between 0.90 and 1.10 and the label 33 index within 0.5 of control.
  - Different mechanism: uninfected labels drop as predicted but label 33 moves by more than 25%, so clean-label overfitting alone does not explain the change.
  - Anything else is inconclusive and reported as such.
