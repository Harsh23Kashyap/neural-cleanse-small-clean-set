"""Cohort rule and primary-endpoint analysis for the clean-image budget extension (fixed in PROTOCOL.md)."""
import numpy as np

import nc_port

DEV_SLICE = (33, 21, 26, 35)
COHORT_SEED, COHORT_K = 2026, 5
POOL_SIZE, POOL_SEED = 100, 7
MAX_STEPS = 100
ARMS = {"full": 0, "pool100": POOL_SIZE}


def seed_for(label):
    return 2000 + label


def cohort():
    pool = [k for k in range(nc_port.NUM_CLASSES) if k not in DEV_SLICE]
    drawn = np.random.default_rng(COHORT_SEED).choice(pool, COHORT_K, replace=False)
    return [nc_port.TARGET] + sorted(int(v) for v in drawn)


def classify(r_clean_median, n_down, k, r_target, index_diff):
    if r_clean_median <= 0.80 and n_down == k:
        return "supported" if 0.75 <= r_target <= 1.25 else "different mechanism"
    if 0.90 <= r_clean_median <= 1.10 and abs(index_diff) <= 0.5:
        return "tie"
    return "inconclusive"


def analyze(norms):
    """norms: {"full": {label: l1_png}, "pool100": {label: l1_png}} over the same cohort."""
    labels = sorted(norms["full"])
    if sorted(norms["pool100"]) != labels:
        raise ValueError("arms cover different labels")
    clean = [k for k in labels if k != nc_port.TARGET]
    ratios = {k: norms["pool100"][k] / norms["full"][k] for k in clean}
    r_clean = float(np.median(list(ratios.values())))
    n_down = sum(r < 1 for r in ratios.values())
    r_target = norms["pool100"][nc_port.TARGET] / norms["full"][nc_port.TARGET]
    mad = {arm: nc_port.mad_test(norms[arm]) for arm in ARMS}
    sep = {arm: float(np.median([norms[arm][k] for k in clean]) / norms[arm][nc_port.TARGET]) for arm in ARMS}
    index_diff = mad["pool100"]["per_label_index"][nc_port.TARGET] - mad["full"]["per_label_index"][nc_port.TARGET]
    return dict(
        clean_ratios=ratios, clean_ratio_median=r_clean, n_clean_down=n_down, n_clean=len(clean),
        sign_test_p_one_sided=float(0.5 ** len(clean)) if n_down == len(clean) else None,
        target_ratio=float(r_target), separation=sep,
        target_index={arm: mad[arm]["per_label_index"][nc_port.TARGET] for arm in ARMS},
        target_index_diff=float(index_diff),
        detected={arm: bool(mad[arm]["min_label"] == nc_port.TARGET and mad[arm]["anomaly_index"] > 2) for arm in ARMS},
        mad=mad, verdict=classify(r_clean, n_down, len(clean), r_target, index_diff))
