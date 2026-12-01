"""Discriminating-power check (quick depth): can a cohort of K uninfected labels show the paper's ordering and resolve a 1.0 index drop?"""
import json
import sys

import numpy as np

MED, MAD, L33 = 64.466667, 13.238736, 16.117647  # README reference output on the released model
# The README MAD already carries the 1.4826 normal constant, so it serves as the standard deviation.
SIGMA = MAD


def index(clean, infected):
    vals = np.append(clean, infected)
    med = np.median(vals)
    mad = 1.4826 * np.median(np.abs(vals - med))
    return abs(infected - med) / mad


def run(k, sims=20000, seed=0):
    rng = np.random.default_rng(seed)
    ctrl = np.array([index(rng.normal(MED, SIGMA, k), L33) for _ in range(sims)])
    # treatment under the hypothesis: uninfected norms shrink by 20%, label 33 unchanged
    trt = np.array([index(rng.normal(0.8 * MED, 0.8 * SIGMA, k), L33) for _ in range(sims)])
    diff = trt - ctrl
    return dict(k=k, ctrl_p05=float(np.percentile(ctrl, 5)), ctrl_median=float(np.median(ctrl)),
                share_ctrl_above_2=float((ctrl > 2).mean()), diff_median=float(np.median(diff)),
                diff_p05=float(np.percentile(diff, 5)), diff_p95=float(np.percentile(diff, 95)))


if __name__ == "__main__":
    out = [run(k) for k in (4, 6, 8, 10, 12, 16)]
    json.dump(out, sys.stdout, indent=1)
    print()
