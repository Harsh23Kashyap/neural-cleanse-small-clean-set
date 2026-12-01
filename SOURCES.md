# Sources

All accessed 2026-12-01.

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Department profile | https://cs.uchicago.edu/people/ben-y-zhao/ | page as served 2026-12-01 | not stated | title, department, email, office |
| Personal homepage | https://people.cs.uchicago.edu/~ravenben/ | page as served 2026-12-01 | not stated | contact line, news list, leave or move check |
| Students page | https://people.cs.uchicago.edu/~ravenben/students.html | page as served 2026-12-01 | not stated | advising note, current students |
| Neural Cleanse paper PDF | https://people.cs.uchicago.edu/~ravenben/publications/pdf/backdoor-sp19.pdf | 17 pages, sha256 413c75d15bda3b6d4e3230d037f90de0ac1a1e2a97e37cf53a0ff0e48e7c305b | not stated in the PDF | authorship, method, detection results, limitations |
| Neural Cleanse code | https://github.com/bolunwang/backdoor | commit e8577747d4670366a02db3818bf60f978d4c6421 (2020-02-28) | MIT (LICENSE file, "Copyright (c) 2018 Bolun Wang") | reverse engineering and MAD outlier code path, dependency pins, README reference output |
| Released infected model | https://github.com/bolunwang/backdoor/blob/master/models/gtsrb_bottom_right_white_4_target_33.h5 | same commit, 6,915,672 bytes | MIT as a repository file; origin of the training images not checked | model to scan in the reproduction |
| Released GTSRB test data | https://github.com/bolunwang/backdoor/blob/master/data/gtsrb_dataset_int.h5 | same commit, 39,344,594 bytes | MIT as a repository file; license of the underlying GTSRB images not verified | clean images for the trigger optimization |
| Fawkes LICENSE | https://raw.githubusercontent.com/Shawn-Shan/fawkes/master/LICENSE | default branch as served 2026-12-01 | BSD-style, "Copyright (c) 2020, SANDLAB, University of Chicago" | second candidate license check |
| Fawkes PyPI metadata | https://pypi.org/pypi/fawkes/json | fawkes 1.0.4 | BSD (PyPI field) | second candidate dependency pins |

Local copies: the paper PDF, its text extraction, rendered pages 6 and 7, and the code clone sit in the shared cache at <workspace>/cache/neural-cleanse-sp19/.

The README's PDF link (https://cs.ucsb.edu/~bolunwang/assets/docs/backdoor-sp19.pdf) returned HTTP 403 and was not used.
