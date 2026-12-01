# Selection

Speed-first shortlist (Harsh, 1 Dec): two candidates, take the first that passes the feasibility gate. Candidate 1 passed, so candidate 2 was not evaluated in full. No paper was named or offered by the professor.

Chosen paper: Neural Cleanse: Identifying and Mitigating Backdoor Attacks in Neural Networks (IEEE S&P 2019).

## Candidate 1: Neural Cleanse (chosen)

- Title: Neural Cleanse: Identifying and Mitigating Backdoor Attacks in Neural Networks
- Venue and year: IEEE Symposium on Security and Privacy, 2019 (the repository README says "at IEEE Security and Privacy 2019"; the PDF carries an IEEE PDF eXpress stamp dated 12/18/2018)
- Authors, as printed on page 1 of the PDF: Bolun Wang (UC Santa Barbara and University of Chicago), Yuanshun Yao, Shawn Shan, Huiying Li, Haitao Zheng, Ben Y. Zhao (University of Chicago), Bimal Viswanath (Virginia Tech). Ben Y. Zhao is the last of 7 authors, and his University of Chicago email address is on page 1.
- Open-access PDF: https://people.cs.uchicago.edu/~ravenben/publications/pdf/backdoor-sp19.pdf (17 pages, sha256 413c75d15bda3b6d4e3230d037f90de0ac1a1e2a97e37cf53a0ff0e48e7c305b). The PDF link in the README (cs.ucsb.edu) returned HTTP 403.
- Code: https://github.com/bolunwang/backdoor, commit e8577747d4670366a02db3818bf60f978d4c6421 (2020-02-28). LICENSE file read: MIT License, "Copyright (c) 2018 Bolun Wang".
- Data: the repository ships the infected GTSRB model (models/gtsrb_bottom_right_white_4_target_33.h5, 6,915,672 bytes) and the test data used for reverse engineering (data/gtsrb_dataset_int.h5, 39,344,594 bytes). Covered by the repository's MIT license as files in the repo; the license of the underlying GTSRB images was not verified in this stage (open question).

### Feasibility gate (candidate 1)

- Authorship: pass. Zhao is a UChicago author and the last author on the PDF itself.
- Access: pass. Open PDF on Zhao's own publications page.
- Artifact: pass with a caveat. MIT-licensed Python code plus the released infected model. The code pins keras==2.2.2, tensorflow-gpu==1.10.1, numpy==1.14.0, h5py==2.6.0 and was "tested on Python 2.7.12 and Python 3.6.8" (README). Those pins were not installed here; a TensorFlow 1.10 install on this Apple laptop is not expected to work, so the plan is a port of the ~466-line visualizer and the 98-line MAD script to current pip packages (PyTorch or current Keras) that loads the released h5 weights. No compile-from-source step.
- Data: pass. The test data and the infected model are in the repository (77 MB clone in the shared cache).
- Compute fit: pass on paper, unmeasured. The README says the scan of all 43 labels "takes roughly 10 min" without naming the hardware. The model is 6 Conv + 2 Dense on 32 x 32 x 3 inputs (paper Table I). CPU time on this laptop is unrun.
- Scale: pass. The README calls the released model "a sample of infected model for traffic sign recognition"; its file name and the paper both describe a white 4 x 4 trigger at the bottom right, but neither says it is the exact model behind Figure 3. It runs at full size with no downscaling. If the 43-label CPU scan runs past 30 minutes, the fallback is label 33 plus a random subset of clean labels for the MAD estimate, which the paper itself does for large label sets (Section IV, low-cost detection).
- Scope rules: pass. Defensive detection on a released model on local data; no live service, no diffusion model.

### Substance scores (judgments, candidate 1)

- Scientific value 18 of 30: one clear detection signal (anomaly index above 2 flags a model) that can be recomputed from a released model.
- Centrality 20 of 25: Zhao is last author and the work comes from his lab; his current focus per the department page is protecting human creatives from generative AI, so this is older core work rather than current work.
- Headroom 14 of 20: the paper lists its own open limits (partial backdoors, larger triggers, multiple infected labels, cost with many labels, non-vision domains).
- Scale invariance 13 of 15: the released model and data run at full size; it may not be the exact model behind the paper's figures.
- Application and fit 9 of 10: security and machine learning, CPU-sized, no attack on anyone's system.
- Total 74 of 100.

## Candidate 2: Fawkes (not evaluated in full)

- Title: Fawkes, the SANDLAB face-cloaking tool (paper details not verified in this stage).
- Code license: LICENSE file read at https://raw.githubusercontent.com/Shawn-Shan/fawkes/master/LICENSE, a BSD-style license, "Copyright (c) 2020, SANDLAB, University of Chicago".
- PyPI package fawkes 1.0.4 (metadata read from https://pypi.org/pypi/fawkes/json) pins tensorflow (==2.4.1) and keras (==2.4.3).
- Not gated further because candidate 1 passed first. Two concerns noted for the record: the exact TensorFlow 2.4.1 pin on this Apple laptop is untested, and the experiment uses face images of real people.

## Why the winner won

Candidate 1 was checked first and passed every gate item: the professor's own authorship, an open PDF, MIT-licensed code, and a released infected model with its test data in the repository. Its primary result (anomaly index and flagged label on the released GTSRB model) can be rerun without training anything.
