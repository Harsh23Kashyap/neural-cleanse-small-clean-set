# Claims

Every sentence and number meant for the site or the email, with its evidence label and source. claims.json holds the same list in machine form, with display_values.

| Id | Claim | Evidence label | Evidence |
|---|---|---|---|
| C1 | With a 100-image clean pool, the reversed-trigger L1 norm went down for 5 of 5 uninfected labels, with a median paired ratio of 0.768 against a registered target of at most 0.80. | actual local execution | results/extension-amend-1/analysis.json (clean_ratio_median, n_clean_down, n_clean); PROTOCOL.md |
| C2 | Per-label ratios, pool over full set: label 0, 0.878; label 6, 0.727; label 14, 0.752; label 25, 0.920; label 31, 0.768. | actual local execution | results/extension-amend-1/analysis.json (clean_ratios) |
| C3 | The infected label 33 norm went from 11.769 to 11.204, a ratio of 0.952, inside the registered band of 0.75 to 1.25. | actual local execution | results/extension-amend-1/analysis.json (norms, target_ratio); PROTOCOL.md |
| C4 | Under the outcome rule sealed before the run, the verdict is supported; the one-sided sign test on 5 of 5 labels gives 0.031. | actual local execution | results/extension-amend-1/analysis.json (verdict, sign_test_p_one_sided); results/freeze.json |
| C5 | In the control arm, which streams all 12,630 test images with the same labels, seeds and step cap, label 33 was the only flagged label, with a 6-label anomaly index of 2.28; with the 100-image pool it was still the only flagged label, at 3.97. | actual local execution | results/extension-amend-1/analysis.json (mad) |
| C6 | Separation, the median uninfected norm over the label 33 norm, fell from 5.45 to 4.39, while the MAD of the 6 norms fell from 19.81 to 9.17. | actual local execution | results/extension-amend-1/analysis.json (separation, mad) |
| C7 | Label 33's reversed-mask mass inside the true 4 x 4 trigger box fell from 69.12% to 56.67%, a drop of 12.45 points; the protocol set no threshold for this check. | actual local execution | results/extension-amend-1/full/label_33.json and pool100/label_33.json (mask_mass_in_trigger_box); PROTOCOL.md |
| C8 | Pool triggers succeeded on 74.8% to 88.6% of held-out images for the 5 uninfected labels and 94.4% for label 33; full-set triggers reached 97.5% to 99.5% on the images they were fitted on. | actual local execution | results/extension-amend-1/*/label_*.json (asr_eval, asr_eval_set) |
| C9 | 7 of 12 optimizations ran to the 100-step cap; the released settings use 1,000 steps. | actual local execution | results/extension-validation.json (checks); per-label steps_run; PROTOCOL.md |
| C10 | For label 33 on the full set, seed 1033 gave a norm of 14.757 and seed 2033 gave 11.769, 20% lower, which is the size of the effect tested. | actual local execution | results/baseline/summary.json (per_label 33); results/extension-amend-1/analysis.json (norms full 33) |
| C11 | The first run failed before any optimization step: 12 of 12 workers exited on a missing output folder, a written amendment fixed the runner, and the second run ran once. | actual local execution | AMENDMENT-1.md; results/extension/extension-run.as-written.json; results/extension-run.json; results/freeze-amendment-1.json |
| C12 | A separately written validator recomputed the result from the raw outputs: 143 of 143 checks passed and 10 of 10 planted corruptions were rejected. | separately implemented local validation | results/extension-validation.json |
| C13 | A clean rerun in the same locked environment gave identical norms for 12 of 12 optimizations and the same supported verdict. | clean rerun | results/rerun.json |
| C14 | On the released model, the port matched the paper's Table II: 96.51% clean accuracy (12,189 of 12,630) and 97.40% original-trigger success (12,097 of 12,420). | actual local execution | results/baseline/summary.json; BASELINE_FIDELITY.md |
| C15 | The reversed label 33 trigger had a PNG L1 norm of 14.757, against 16.118 in the code's README and 14.71 in the paper's Fig. 6(b). | actual local execution | results/baseline/summary.json; BASELINE_FIDELITY.md |
| C16 | Scope: one released GTSRB model with one infected label (33), 6 of its 43 labels, one 100-image pool and one run per label and arm. | actual local execution | results/extension-amend-1/analysis.json (cohort); PROTOCOL.md |
| C17 | Not run: the full 43-label scan, other seeds, pools, pool sizes or step caps, and a rerun in a freshly built environment. | unrun | PROTOCOL.md; CONTINUATION.md |

Not claimed: "fresh reproduced". The clean rerun reused the locked venv instead of rebuilding it. The result does not contradict the paper, which assumes "a set of correctly labeled samples" and gives no size, so no sensitive finding is set.
