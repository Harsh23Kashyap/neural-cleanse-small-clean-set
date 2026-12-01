"""Sealed extension run: the cohort under the full test stream and under a 100-image clean pool, paired by label and seed."""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import nc_analysis  # noqa: E402
import nc_port  # noqa: E402
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
WORKER = os.path.join(PKG, "scripts", "nc_label_worker.py")
MODEL = os.path.join(PKG, "..", "..", "cache", "neural-cleanse-sp19", "repo", "models", "gtsrb_bottom_right_white_4_target_33.h5")
DATA = os.path.join(PKG, "..", "..", "cache", "neural-cleanse-sp19", "repo", "data", "gtsrb_dataset_int.h5")
SEALED = ("PROTOCOL.md", "scripts/run_extension.py", "scripts/nc_label_worker.py", "src/nc_port.py", "src/nc_analysis.py")


def preflight(pkg):
    """Problems that stop the run: no seal, a changed sealed file, or results already present."""
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal: results/freeze.json is missing"]
    problems = integrity.check_seal(pkg)
    with open(os.path.join(pkg, "results", "freeze.json")) as f:
        covered = json.load(f)["files"]
    problems += [f"seal does not cover {rel}" for rel in SEALED if rel not in covered]
    for rel in ("results/extension", "results/extension-run.json"):
        if os.path.exists(os.path.join(pkg, rel)):
            problems.append(f"refusing to overwrite {rel}")
    return problems


def main():
    problems = preflight(PKG)
    if problems:
        sys.exit("run_extension refused: " + "; ".join(problems))
    out = os.path.join(PKG, "results", "extension")
    os.makedirs(os.path.join(out, "receipts"))
    labels = nc_analysis.cohort()
    jobs = [(arm, label) for arm in nc_analysis.ARMS for label in labels]

    def one(job):
        arm, label = job
        dst = os.path.join(out, arm, f"label_{label:02d}.json")
        cmd = [PY, WORKER, "--label", str(label), "--seed", str(nc_analysis.seed_for(label)), "--out", dst,
               "--n-clean", str(nc_analysis.ARMS[arm]), "--subset-seed", str(nc_analysis.POOL_SEED),
               "--max-steps", str(nc_analysis.MAX_STEPS), "--threads", "2"]
        rec = integrity.run_with_receipt(cmd, os.path.join(out, "receipts", f"{arm}_label_{label:02d}.json.gz"),
                                         timeout=3600, inputs=(MODEL, DATA))
        return arm, label, rec["returncode"], dst

    with ThreadPoolExecutor(max_workers=3) as ex:
        results = list(ex.map(one, jobs))
    norms = {arm: {} for arm in nc_analysis.ARMS}
    failed = []
    for arm, label, rc, dst in results:
        if rc == 0 and os.path.exists(dst):
            with open(dst) as f:
                norms[arm][label] = json.load(f)["l1_png"]
        else:
            failed.append({"arm": arm, "label": label, "returncode": rc})
    analysis = nc_analysis.analyze(norms) if not failed else {"verdict": "inconclusive", "reason": "failed runs", "failed": failed}
    analysis.update(label="actual local execution", cohort=labels, norms=norms, finished_at=nc_port.timestamp())
    with integrity.open_new(os.path.join(out, "analysis.json")) as f:
        nc_port.dump(analysis, f)
    outputs = [os.path.relpath(r[3], PKG) for r in results if os.path.exists(r[3])] + ["results/extension/analysis.json"]
    with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
        nc_port.dump(dict(ran=True, exit_code=0 if not failed else 1, failure_kept=bool(failed), failed=failed,
                          outputs=outputs, verdict=analysis["verdict"]), f)
    print(json.dumps({k: analysis.get(k) for k in ("verdict", "clean_ratio_median", "target_ratio", "target_index")}))


if __name__ == "__main__":
    main()
