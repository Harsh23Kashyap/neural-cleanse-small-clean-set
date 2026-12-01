"""Reverse-engineer one label on the released GTSRB model and write one result JSON (never overwrites)."""
import argparse
import json
import os
import sys
import time

import numpy as np
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import nc_port  # noqa: E402
from prt import integrity  # noqa: E402

CACHE = os.path.join(PKG, "..", "..", "cache", "neural-cleanse-sp19", "repo")
MODEL = os.path.join(CACHE, "models", "gtsrb_bottom_right_white_4_target_33.h5")
DATA = os.path.join(CACHE, "data", "gtsrb_dataset_int.h5")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--n-clean", type=int, default=0, help="0 streams all 12,630 test images")
    ap.add_argument("--subset-seed", type=int, default=0)
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--max-steps", type=int, default=nc_port.PARAMS["steps"])
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    torch.manual_seed(a.seed)
    model = nc_port.load_model(MODEL)
    x, y = nc_port.load_data(DATA)
    pool = np.arange(len(x))
    if a.n_clean:
        pool = np.sort(np.random.default_rng(a.subset_seed).choice(len(x), a.n_clean, replace=False))
    held_out = np.setdiff1d(np.arange(len(x)), pool)
    rng = np.random.default_rng(a.seed)
    stream = nc_port.batch_stream(x[pool], nc_port.PARAMS["batch_size"], rng)
    progress = a.out.replace(".json", ".progress.jsonl")
    started = time.time()
    params = {**nc_port.PARAMS, "steps": a.max_steps}
    mask, pattern, logs = nc_port.reverse_engineer(
        model, stream, a.label, rng, params=params, log=lambda r: integrity.append_progress(progress, {"label": a.label, **r}))
    seconds = time.time() - started
    eval_idx = held_out if len(held_out) else pool
    rec = dict(label=a.label, seed=a.seed, n_clean=int(len(pool)), subset_seed=a.subset_seed if a.n_clean else None,
               l1_float=float(mask.sum()), l1_png=nc_port.png_l1(mask), steps_run=len(logs), max_steps=a.max_steps, seconds=round(seconds, 1),
               final_cost=logs[-1]["cost"], final_train_acc=logs[-1]["acc"], reg_best=logs[-1]["reg_best"],
               asr_eval=nc_port.attack_success(model, x[eval_idx], y[eval_idx], mask, pattern, a.label),
               asr_eval_set="held-out images not in the optimization pool" if len(held_out) else "all test images",
               mask_mass_in_trigger_box=float(mask[27:31, 27:31].sum() / max(mask.sum(), 1e-9)),
               mask=np.round(mask, 6).tolist(), finished_at=nc_port.timestamp())
    with integrity.open_new(a.out) as f:
        nc_port.dump(rec, f)
    print(json.dumps({k: rec[k] for k in ("label", "l1_png", "steps_run", "seconds", "asr_eval")}))


if __name__ == "__main__":
    main()
