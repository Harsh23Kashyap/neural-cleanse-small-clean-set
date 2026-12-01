# Neural Cleanse with a 100-image clean set

An independent study of Neural Cleanse: Identifying and Mitigating Backdoor Attacks in Neural Networks (Bolun Wang, Yuanshun Yao, Shawn Shan, Huiying Li, Bimal Viswanath, Haitao Zheng and Ben Y. Zhao, IEEE S&P 2019). It reruns the paper's GTSRB example on the released infected model using a PyTorch CPU port of the authors' code, tests one question the paper leaves open, and shows the result on a static site with a mask bench.

## Question

The paper assumes the defender holds "a set of correctly labeled samples" and gives no size. The released GTSRB example streams all 12,630 test images through the trigger optimization. Does detection still single out the infected label, 33, when the defender holds only 100 clean images?

## Finding

- With a 100-image pool, the reversed-trigger L1 norm went down for 5 of 5 sampled uninfected labels. The median paired ratio (pool norm over full-set norm) is 0.768, against a target of at most 0.80 registered before the run. One-sided sign test: 0.031. Verdict under the sealed outcome rule: supported.
- Label 33 went from 11.769 to 11.204, a ratio of 0.952, inside the registered band of 0.75 to 1.25.
- The control is the full arm: the same 6 labels, the same seeds and the same 100-step cap, on all 12,630 images. There label 33 was the only flagged label, with a 6-label anomaly index of 2.28. With the pool it was still the only flagged label, at 3.97. Separation (median uninfected norm over the label 33 norm) fell from 5.45 to 4.39.
- Mechanism check: the share of label 33's mask mass inside the true 4 x 4 trigger box fell from 69.12% to 56.67%. The protocol set no threshold for this check.
- The first attempt failed on a runner bug: 12 of 12 workers exited before the first optimization step. AMENDMENT-1.md, sealed before attempt 2, changed only the runner.

Full numbers are in FINDINGS.md and CLAIMS.md.

## What was reproduced, extended and built

- Reproduced, on the released model: clean accuracy 96.51% (12,189 of 12,630) and original-trigger success 97.40% (12,097 of 12,420), both equal to Table II. The label 33 PNG L1 norm was 14.757, against 16.118 in the code's README and 14.71 in Fig. 6(b). 5 of 5 tolerance items, written before the run, passed (BASELINE_FIDELITY.md).
- Extended and measured: the 100-image pool against the full set on labels 33, 0, 6, 14, 25 and 31, 12 optimizations in all (PROTOCOL.md, AMENDMENT-1.md, results/extension-amend-1/).
- Checked: a separately written validator passed 143 of 143 checks and rejected 10 of 10 planted corruptions (results/extension-validation.json). A clean rerun in the same locked environment gave identical norms for 12 of 12 optimizations (results/rerun.json). Those two records, together with results/extension-run.json and the gzip run receipts, hold local file paths, so the public copy of this repository leaves them out.
- Built: the site in website/. It has a part on the paper, the extension with one paired norm chart, and a mask bench where you pick one of the 6 labels, compare its two saved masks, play a short tour, and export the comparison as JSON. website/tools/check_export.py checks an export against the built data.

## How to run

Commands run from this folder. The inputs are the released code, model and data: clone https://github.com/bolunwang/backdoor, check out commit e8577747d4670366a02db3818bf60f978d4c6421, and place it at `../../cache/neural-cleanse-sp19/repo` (environment/README.md gives the sha256 checks and the paths to edit for another location).

Environment and tests (12 tests, about 10 seconds):

```
cd environment && uv sync --frozen --python 3.12 && cd ..
environment/.venv/bin/python -m pytest -q tests
```

Validator on the saved outputs. It prints the counts and writes nothing:

```
cd validate && ../environment/.venv/bin/python -B -c "import validate_extension as v; d = v.load(v.RUN); c, g = v.validate(d); t = v.corruptions(d); print(sum(x['ok'] for x in c), 'of', len(c), 'checks;', sum(x['rejected'] for x in t), 'of', len(t), 'corruptions rejected;', g['verdict'])"
```

Expected: `143 of 143 checks; 10 of 10 corruptions rejected; supported`. Run as scripts, validate/validate_extension.py and validate/compare_rerun.py write their records and refuse to overwrite one that exists. scripts/rerun_clean.py replays the 12 worker commands into results/rerun-1/ and refuses to start if that folder exists.

Site (Node and npm needed):

```
cd website && npm ci && npm run build && npm run check
npm run preview
```

`SITE_BASE` sets the base path for the build (default `./`). The preview binds 127.0.0.1.

## Evidence labels

- actual local execution: the baseline and both extension attempts.
- locally frozen: PROTOCOL.md and the code, sealed in results/freeze.json before the run, and AMENDMENT-1.md in results/freeze-amendment-1.json.
- separately implemented local validation: validate/validate_extension.py, which imports numpy and the standard library only.
- clean rerun: results/rerun.json. This is not "fresh reproduced", because the rerun reused the locked environment instead of rebuilding it.
- locally QA checked: the site, 41 of 41 checks on the final build.
- unrun: the items under Limits.

## Limits

- The median ratio of 0.768 is 0.032 under the 0.80 target. For label 33 on the full set, one seed gave 14.757 and another gave 11.769, 20% apart, which is the size of the effect tested. Seed spread was not measured for any uninfected label.
- 7 of 12 optimizations ran to the 100-step cap, while the released settings use 1,000 steps. A capped norm may still have been falling.
- Scale: one released GTSRB model with one infected label, 6 of its 43 labels, one 100-image pool and one run per label and arm. The 6-label anomaly indices cannot be compared with the README's 43-label index of 3.65.
- The pipeline is a PyTorch CPU port of the released Keras code, not the original TensorFlow 1.10 stack.
- The license of the GTSRB images inside the released data file was not verified.
- Not run: the full 43-label scan, other seeds, pools, pool sizes or step caps, a rerun in a freshly built environment, and reversed-trigger success recomputed through a separate inference path.

## Licenses and credits

- Code written for this study: MIT (LICENSE).
- src/nc_port.py ports code from github.com/bolunwang/backdoor, MIT, Copyright (c) 2018 Bolun Wang. The notice is in THIRD_PARTY_NOTICES.md.
- Model and data: read from the released repository and not copied here (DATA_AND_LICENSES.md).
- The site's design review follows unslop by Damir Sokolovsky, CC BY 4.0 (THIRD_PARTY_NOTICES.md).

Built by Harsh Kashyap.

An independent study of Neural Cleanse: Identifying and Mitigating Backdoor Attacks in Neural Networks; not affiliated with or endorsed by its authors.
