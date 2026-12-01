"""Baseline on the released checkpoint: accuracy, original-trigger attack success, and the dev-slice label scan."""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import nc_port  # noqa: E402
from prt import integrity  # noqa: E402
from nc_label_worker import DATA, MODEL  # noqa: E402

OUT = os.path.join(PKG, "results", "baseline")
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")


def dev_slice():
    clean = [k for k in range(nc_port.NUM_CLASSES) if k != nc_port.TARGET]
    return [nc_port.TARGET] + sorted(int(v) for v in np.random.default_rng(0).choice(clean, 3, replace=False))


def main():
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    os.makedirs(os.path.join(OUT, "receipts"))
    model = nc_port.load_model(MODEL)
    x, y = nc_port.load_data(DATA)
    acc = float((nc_port.predict(model, x) == y).mean())
    keep = y != nc_port.TARGET
    asr = float((nc_port.predict(model, nc_port.stamp_trigger(x[keep])) == nc_port.TARGET).mean())
    labels = dev_slice()

    def one(label):
        out = os.path.join(OUT, f"label_{label:02d}.json")
        cmd = [PY, os.path.join(PKG, "scripts", "nc_label_worker.py"), "--label", str(label), "--seed", str(1000 + label),
               "--out", out, "--threads", "3"]
        rec = integrity.run_with_receipt(cmd, os.path.join(OUT, "receipts", f"label_{label:02d}.json.gz"), timeout=3600,
                                         inputs=(MODEL, DATA))
        return label, rec["returncode"], out

    with ThreadPoolExecutor(max_workers=4) as ex:
        runs = list(ex.map(one, labels))
    norms, per_label = {}, {}
    for label, rc, out in runs:
        if rc == 0 and os.path.exists(out):
            with open(out) as f:
                r = json.load(f)
            norms[label] = r["l1_png"]
            per_label[label] = {k: r[k] for k in ("l1_png", "l1_float", "steps_run", "seconds", "asr_eval", "mask_mass_in_trigger_box")}
        else:
            per_label[label] = {"failed": True, "returncode": rc}
    summary = dict(label="actual local execution", model_sha256=integrity.sha256_file(MODEL), data_sha256=integrity.sha256_file(DATA),
                   n_test=int(len(x)), clean_accuracy=acc, n_non_target=int(keep.sum()), original_trigger_asr=asr,
                   dev_slice=labels, per_label=per_label,
                   mad_on_dev_slice=nc_port.mad_test(norms) if len(norms) >= 3 else None, finished_at=nc_port.timestamp())
    with integrity.open_new(os.path.join(OUT, "summary.json")) as f:
        nc_port.dump(summary, f)
    print(json.dumps({k: summary[k] for k in ("clean_accuracy", "original_trigger_asr", "dev_slice")}))
    print(json.dumps(per_label))


if __name__ == "__main__":
    main()
