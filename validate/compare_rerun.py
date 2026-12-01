"""Compare the clean rerun (results/rerun-1) with attempt 2 by PROTOCOL.md's rerun rule: each PNG L1 norm within 2%
and the verdict exactly. Uses the separate validator for the integrity checks and the recomputation."""
import json
import os
import sys

import validate_extension as v

RERUN = "results/rerun-1"
OUT = "results/rerun.json"
REL_TOL = 0.02
COMMAND = ("cd ../../toolkit && PYTHONDONTWRITEBYTECODE=1 python3 -m prt heavy -- "
           "./environment/.venv/bin/python -B "
           "./scripts/rerun_clean.py")


def main():
    first, second = v.load(v.RUN), v.load(RERUN)
    checks, got = v.validate(second, compare_claims=False)
    bad_checks = [c["name"] for c in checks if not c["ok"]]
    with open(os.path.join(v.PKG, RERUN, "run.json")) as f:
        run = json.load(f)
    failed_jobs = [j["receipt"] for j in run["jobs"] if j["returncode"] != 0]
    cohort = v.protocol_cohort()
    differences, per_label = [], []
    for arm in v.ARM_SIZE:
        for k in cohort:
            a, b = first["results"][(arm, k)], second["results"].get((arm, k))
            if b is None:
                differences.append(f"{arm}/label_{k:02d}: missing in the rerun")
                continue
            rel = b["l1_png"] / a["l1_png"] - 1
            per_label.append({"arm": arm, "label": k, "l1_png_first": a["l1_png"], "l1_png_rerun": b["l1_png"],
                              "relative_difference": rel, "steps_first": a["steps_run"], "steps_rerun": b["steps_run"],
                              "max_abs_mask_difference": max(abs(x - y) for ra, rb in zip(a["mask"], b["mask"]) for x, y in zip(ra, rb)),
                              "mask_mass_in_trigger_box": [a["mask_mass_in_trigger_box"], b["mask_mass_in_trigger_box"]],
                              "asr_eval": [a["asr_eval"], b["asr_eval"]]})
            if abs(rel) > REL_TOL:
                differences.append(f"{arm}/label_{k:02d}.l1_png: {a['l1_png']:.6f} then {b['l1_png']:.6f} ({rel:+.2%}, tolerance 2%)")
    first_verdict = v.recompute(first["results"], cohort)["verdict"]
    rerun_verdict = got["verdict"] if got else None
    if rerun_verdict != first_verdict:
        differences.append(f"verdict: {first_verdict} then {rerun_verdict}")
    if failed_jobs:
        differences.append(f"failed rerun jobs: {failed_jobs}")
    if bad_checks:
        differences.append(f"rerun integrity checks failed: {bad_checks}")
    rec = {
        "label": "clean rerun",
        "environment": ("the locked environment/.venv (uv.lock under the seal), not rebuilt; workers run with python -B, "
                        "PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, and PYTHONPYCACHEPREFIX, XDG_CACHE_HOME, TORCH_HOME and "
                        "TORCHINDUCTOR_CACHE_DIR pointed at results/rerun-1/no-cache, absent at the start"),
        "commands": [COMMAND] + [" ".join(j["cmd"]) for j in run["jobs"]],
        "run_dir": RERUN, "compared_with": v.RUN,
        "compared": [f"{arm}/label_{k:02d}.l1_png" for arm in v.ARM_SIZE for k in cohort] + ["verdict"],
        "excluded_fields": ["seconds", "finished_at", "mask (bit-identical masks not expected across runs, PROTOCOL.md)",
                            "steps_run", "asr_eval", "mask_mass_in_trigger_box", "reg_best", "final_cost", "final_train_acc"],
        "tolerances": {"l1_png": "relative 0.02 per label and arm", "verdict": "exact"},
        "matched": not differences,
        "differences": differences,
        "verdict": {"first": first_verdict, "rerun": rerun_verdict},
        "primary_endpoint": {"first": v.recompute(first["results"], cohort)["clean_ratio_median"],
                             "rerun": got["clean_ratio_median"] if got else None},
        "rerun_recomputed": None if got is None else {
            "clean_ratios": got["clean_ratios"], "n_clean_down": got["n_clean_down"], "target_ratio": got["target_ratio"],
            "anomaly_index": {arm: got["mad"][arm]["anomaly_index"] for arm in v.ARM_SIZE},
            "flagged": {arm: got["mad"][arm]["flagged"] for arm in v.ARM_SIZE}, "capped": got["capped"]},
        "per_label": per_label,
        "integrity_checks": {"n": len(checks), "failed": bad_checks},
        "run": {"started": run["started"], "finished": run["finished"], "concurrency": run["concurrency"],
                "threads_per_worker": 2, "jobs": len(run["jobs"]), "failed_jobs": failed_jobs,
                "no_cache_files": sorted(os.path.relpath(os.path.join(d, n), v.PKG)
                                         for d, _, names in os.walk(os.path.join(v.PKG, RERUN, "no-cache")) for n in names)},
    }
    with open(os.path.join(v.PKG, OUT), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "differences": differences, "verdict": rec["verdict"],
                      "primary_endpoint": rec["primary_endpoint"]}))
    return 0 if rec["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
