# Substance

## What an expert learns

On the released GTSRB model, cutting Neural Cleanse's clean set from 12,630 images to 100 shrank the reversed-trigger norms of 5 of 5 sampled uninfected labels (median ratio 0.768) while label 33 barely moved (0.952), yet label 33 stayed the only flagged label, because the spread of the uninfected norms shrank too (6-label anomaly index 2.28 in the full arm, 3.97 with the pool).

## Strongest objection

The effect is about as large as the run-to-run noise. Label 33's full-set norm moved by 20% between two seeds (14.757 and 11.769). 7 of 12 runs stopped at a 100-step cap, while the released settings use 1,000. With one seed per label, the margin under the 0.80 target (0.032) is small next to a seed-to-seed spread that was measured once. The sign test speaks to the direction of the change, not to whether the median shrink clears 20%. Several seeds per label, run without the cap, would settle it.

## Auditor verdict

Accept, as a narrow result. The question tests an assumption the paper leaves open (no size for the clean set), the outcome rule was sealed before the run, and the result holds up under a separately written validator (143 of 143 checks, 10 of 10 planted corruptions rejected) and a clean rerun (12 of 12 norms identical). All 17 claims trace to their evidence files. The limit is the one stated above: one seed per label, a 0.032 margin under the 0.80 target, and a measured 20% seed spread for label 33. So the package shows that the norms shrink with a 100-image pool on this one model; it does not show by how much in general. Several seeds per label without the 100-step cap would settle that. Audit of 1 Dec 2026; details in AUDIT.md.
