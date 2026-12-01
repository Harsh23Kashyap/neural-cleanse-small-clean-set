# Data and licenses

| Item | Source | License | In this package |
|---|---|---|---|
| Paper PDF | IEEE S&P 2019, Neural Cleanse | not checked for redistribution | No. Kept in the shared cache only |
| Released code | github.com/bolunwang/backdoor, commit e8577747d4670366a02db3818bf60f978d4c6421 | MIT, Copyright (c) 2018 Bolun Wang | No copy. src/nc_port.py is a PyTorch port, notice in THIRD_PARTY_NOTICES.md |
| Infected model, models/gtsrb_bottom_right_white_4_target_33.h5 | same repository and commit, sha256 7652148505cb3443ef3ae2ad3ab14e168b35f3011478bad0ef47a21db0494bd3 | shipped in the MIT repository | No. Read from the cache |
| Test data, data/gtsrb_dataset_int.h5 (12,630 GTSRB test images) | same repository and commit, sha256 6e8553b5dfd1523e382e3fe56925aae096e4a5a2a91b1c2ab2d5b4ab6102709c | the license of the underlying GTSRB images was not verified | No. Read from the cache |
| Run outputs in results/ | produced here from the model and data | MIT, with this package's code | Yes. Norms, reversed masks as numbers, success rates, receipts and logs. No dataset image or trigger pattern |
| Site data, website/dist/data.json | projected from results/extension-amend-1 | MIT, with this package's code | Yes. 12 reversed masks as 8-bit levels and the claims. No image from the dataset |

## Dependencies

Python, from environment/uv.lock (license fields read from the installed package metadata on 2026-12-01):

- numpy 2.2.6: BSD
- torch 2.15.0: Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ISC AND MIT AND Zlib
- pillow 11.3.0: MIT-CMU
- scipy 1.15.3: BSD
- pytest 8.3.3: MIT
- h5py 3.16.0: BSD-3-Clause

Site build tools, the dev dependencies in website/package.json as installed in website/node_modules:

- vite 7.3.8: MIT
- typescript 5.9.3: Apache-2.0

## Our code

The code written for this study (src/, scripts/, validate/, tests/, website/ sources, build scripts and tools) is under the MIT license in LICENSE. MIT allows this, and none of the dependencies above requires a different license for it.

## Method credit

The site's design review follows unslop by Damir Sokolovsky (CC BY 4.0). No unslop text or code is copied (THIRD_PARTY_NOTICES.md).
