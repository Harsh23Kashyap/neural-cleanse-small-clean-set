"""Amendment 1 run: the sealed extension jobs, written to a new run directory whose arm folders exist before any worker starts."""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import run_extension as sealed  # noqa: E402  (its import also puts src/ and the toolkit on sys.path)
import nc_analysis  # noqa: E402
import nc_port  # noqa: E402
from prt import integrity  # noqa: E402

RUN = "results/extension-amend-1"
SEALS = ("results/freeze.json", "results/freeze-amendment-1.json")
AMENDED = ("AMENDMENT-1.md", "scripts/run_extension_amend1.py")


def preflight(pkg):
    """Problems that stop the run: a missing or broken seal, or this run directory already present."""
    problems = []
    for seal, needed in zip(SEALS, (sealed.SEALED, AMENDED)):
        path = os.path.join(pkg, seal)
        if not os.path.exists(path):
            problems.append(f"no seal: {seal} is missing")
            continue
        problems += integrity.check_seal(pkg, seal)
        with open(path) as f:
            covered = json.load(f)["files"]
        problems += [f"{seal} does not cover {rel}" for rel in needed if rel not in covered]
    if os.path.exists(os.path.join(pkg, RUN)):
        problems.append(f"refusing to overwrite {RUN}")
    return problems


def main():
    problems = preflight(PKG)
    if problems:
        sys.exit("run_extension_amend1 refused: " + "; ".join(problems))
    started = nc_port.timestamp()
    out = os.path.join(PKG, RUN)
    os.makedirs(os.path.join(out, "receipts"))
    for arm in nc_analysis.ARMS:
        os.makedirs(os.path.join(out, arm))
    labels = nc_analysis.cohort()
    jobs = [(arm, label) for arm in nc_analysis.ARMS for label in labels]

    def one(job):
        arm, label = job
        dst = os.path.join(out, arm, f"label_{label:02d}.json")
        cmd = [sealed.PY, sealed.WORKER, "--label", str(label), "--seed", str(nc_analysis.seed_for(label)), "--out", dst,
               "--n-clean", str(nc_analysis.ARMS[arm]), "--subset-seed", str(nc_analysis.POOL_SEED),
               "--max-steps", str(nc_analysis.MAX_STEPS), "--threads", "2"]
        rec = integrity.run_with_receipt(cmd, os.path.join(out, "receipts", f"{arm}_label_{label:02d}.json.gz"),
                                         timeout=3600, inputs=(sealed.MODEL, sealed.DATA))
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
    outputs = [os.path.relpath(r[3], PKG) for r in results if os.path.exists(r[3])] + [f"{RUN}/analysis.json"]
    with integrity.open_new(os.path.join(out, "run.json")) as f:
        nc_port.dump(dict(ran=True, started=started, finished=nc_port.timestamp(), exit_code=0 if not failed else 1,
                          failure_kept=bool(failed), failed=failed, outputs=outputs, receipts=len(results),
                          verdict=analysis["verdict"]), f)
    print(json.dumps({k: analysis.get(k) for k in ("verdict", "clean_ratio_median", "target_ratio", "target_index")}))


if __name__ == "__main__":
    main()
