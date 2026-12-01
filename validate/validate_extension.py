"""Separate validator for the extension run. Written from the raw outputs, PROTOCOL.md, AMENDMENT-1.md and the
paper's MAD rule (mad_outlier_detection.py in the released repository); imports nothing from src/ or scripts/."""
import copy
import glob
import gzip
import hashlib
import json
import math
import os
import statistics
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "results/extension-amend-1"
OUT = "results/extension-validation.json"

INFECTED = 33
DEV_SLICE = (21, 26, 35, 33)
N_LABELS = 43
N_TEST = 12630
ARM_SIZE = {"full": N_TEST, "pool100": 100}
POOL_SEED, COHORT_SEED, SEED_BASE, MAX_STEPS, THREADS = 7, 2026, 2000, 100, "2"
TRIGGER = (27, 31)  # rows and columns 27 to 30
MODEL_SHA = "7652148505cb3443ef3ae2ad3ab14e168b35f3011478bad0ef47a21db0494bd3"
DATA_SHA = "6e8553b5dfd1523e382e3fe56925aae096e4a5a2a91b1c2ab2d5b4ab6102709c"
MAD_CONSTANT = 1.4826
EXACT = 1e-9
SEALS = ("results/freeze.json", "results/freeze-amendment-1.json")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def protocol_cohort():
    candidates = [k for k in range(N_LABELS) if k not in DEV_SLICE]
    drawn = np.random.default_rng(COHORT_SEED).choice(candidates, 5, replace=False)
    return [INFECTED] + sorted(int(k) for k in drawn)


def protocol_pool():
    return sorted(int(i) for i in np.random.default_rng(POOL_SEED).choice(N_TEST, 100, replace=False))


def load(run_dir):
    base = os.path.join(PKG, run_dir)
    data = {"results": {}, "progress": {}, "receipts": {}, "claims": None, "run": None, "files": []}
    for path in sorted(glob.glob(os.path.join(base, "*", "label_*.json"))):
        arm, label = os.path.basename(os.path.dirname(path)), int(os.path.basename(path)[6:8])
        with open(path) as f:
            data["results"][(arm, label)] = json.load(f)
        with open(path.replace(".json", ".progress.jsonl")) as f:
            data["progress"][(arm, label)] = [json.loads(line) for line in f if line.strip()]
        data["files"] += [path, path.replace(".json", ".progress.jsonl")]
    for path in sorted(glob.glob(os.path.join(base, "receipts", "*.json.gz"))):
        name = os.path.basename(path)[:-len(".json.gz")]
        arm, label = name.rsplit("_label_", 1)
        with gzip.open(path, "rt") as f:
            data["receipts"][(arm, int(label))] = json.load(f)
        data["files"].append(path)
    for key, name in (("claims", "analysis.json"), ("run", "run.json")):
        path = os.path.join(base, name)
        if os.path.exists(path):
            with open(path) as f:
                data[key] = json.load(f)
            data["files"].append(path)
    return data


def flag(cmd, name):
    return cmd[cmd.index(name) + 1] if name in cmd else None


def png_l1(mask):
    return sum(math.floor(v * 255) for row in mask for v in row) / 255


def png_tolerance(mask):
    # the stored mask is rounded to 6 decimals, so a pixel within 1e-6 of a nonzero 1/255 step may floor either way
    near = sum(1 for row in mask for v in row if round(v * 255) >= 1 and abs(v * 255 - round(v * 255)) < 255e-6)
    return (near + 1) / 255


def mad_summary(norms):
    values = list(norms.values())
    med = statistics.median(values)
    mad = MAD_CONSTANT * statistics.median(abs(v - med) for v in values)
    low = min(norms, key=norms.get)
    flagged = sorted((k for k, v in norms.items() if v < med and abs(v - med) / mad > 2), key=norms.get)
    return {"median": med, "mad": mad, "min_label": low, "anomaly_index": abs(norms[low] - med) / mad,
            "flagged": flagged, "target_index": abs(norms[INFECTED] - med) / mad,
            "per_label_index": {k: (med - v) / mad for k, v in norms.items()}}


def verdict(ratios, target_ratio, index_diff, failed):
    if failed:
        return "inconclusive"
    med = statistics.median(ratios.values())
    dropped = med <= 0.80 and all(r < 1 for r in ratios.values())
    if dropped and 0.75 <= target_ratio <= 1.25:
        return "supported"
    if dropped:
        return "different mechanism"
    if 0.90 <= med <= 1.10 and abs(index_diff) <= 0.5:
        return "tie"
    return "inconclusive"


def recompute(results, cohort):
    norms = {arm: {k: results[(arm, k)]["l1_png"] for k in cohort if (arm, k) in results} for arm in ARM_SIZE}
    clean = [k for k in cohort if k != INFECTED]
    ratios = {k: norms["pool100"][k] / norms["full"][k] for k in clean}
    down = sum(1 for r in ratios.values() if r < 1)
    mad = {arm: mad_summary(norms[arm]) for arm in ARM_SIZE}
    target_ratio = norms["pool100"][INFECTED] / norms["full"][INFECTED]
    index_diff = mad["pool100"]["target_index"] - mad["full"]["target_index"]
    return {
        "norms": norms, "clean_ratios": ratios, "clean_ratio_median": statistics.median(ratios.values()),
        "n_clean": len(clean), "n_clean_down": down,
        "sign_test_p_one_sided": sum(math.comb(len(clean), i) for i in range(down, len(clean) + 1)) / 2 ** len(clean),
        "target_ratio": target_ratio, "target_index_diff": index_diff, "mad": mad,
        "detected": {arm: mad[arm]["min_label"] == INFECTED and INFECTED in mad[arm]["flagged"] for arm in ARM_SIZE},
        "separation": {arm: statistics.median(norms[arm][k] for k in clean) / norms[arm][INFECTED] for arm in ARM_SIZE},
        "capped": sum(1 for r in results.values() if r["steps_run"] >= r["max_steps"]),
        "verdict": verdict(ratios, target_ratio, index_diff, failed=False),
    }


def close(a, b, tol=EXACT):
    return isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) <= tol


def validate(data, compare_claims=True):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    cohort = protocol_cohort()
    expected = {(arm, k) for arm in ARM_SIZE for k in cohort}
    check("cohort rule reproduces labels 33, 0, 6, 14, 25, 31", cohort == [33, 0, 6, 14, 25, 31], str(cohort))
    check("result files are exactly 6 labels x 2 arms", set(data["results"]) == expected,
          f"{len(data['results'])} files; missing {sorted(expected - set(data['results']))}; extra {sorted(set(data['results']) - expected)}")
    check("one receipt per result file", set(data["receipts"]) == expected, f"{len(data['receipts'])} receipts")
    pool = protocol_pool()
    check("pool rule gives 100 distinct test indices", len(set(pool)) == 100 and 0 <= pool[0] and pool[-1] < N_TEST,
          f"first {pool[:3]}, last {pool[-1]}")

    for (arm, k), r in sorted(data["results"].items()):
        tag = f"{arm}/label_{k:02d}"
        ident = (r.get("label") == k and r.get("seed") == SEED_BASE + k and r.get("max_steps") == MAX_STEPS
                 and r.get("n_clean") == ARM_SIZE.get(arm)
                 and r.get("subset_seed") == (POOL_SEED if arm == "pool100" else None))
        check(f"{tag}: label, seed 2000+label, step cap, pool size and pool seed", ident,
              f"label {r.get('label')}, seed {r.get('seed')}, n_clean {r.get('n_clean')}, subset_seed {r.get('subset_seed')}")
        eval_set = "held-out images not in the optimization pool" if arm == "pool100" else "all test images"
        check(f"{tag}: attack-success evaluation set matches the arm", r.get("asr_eval_set") == eval_set
              and 0 <= r.get("asr_eval", -1) <= 1, f"{r.get('asr_eval_set')}, {r.get('asr_eval')}")
        mask = r.get("mask", [])
        shape_ok = len(mask) == 32 and all(len(row) == 32 for row in mask)
        in_range = shape_ok and all(0 <= v <= 1 for row in mask for v in row)
        total = sum(v for row in mask for v in row) if shape_ok else float("nan")
        box = sum(mask[i][j] for i in range(*TRIGGER) for j in range(*TRIGGER)) if shape_ok else float("nan")
        check(f"{tag}: mask is 32 x 32 in [0, 1]", in_range)
        check(f"{tag}: mask sum equals l1_float", shape_ok and close(total, r.get("l1_float"), 1024 * 5e-7 + 1e-5),
              f"{total:.6f} against {r.get('l1_float')}")
        if shape_ok:
            tol = png_tolerance(mask)
            check(f"{tag}: PNG L1 from the mask equals l1_png", close(png_l1(mask), r.get("l1_png"), tol),
                  f"{png_l1(mask):.6f} against {r.get('l1_png')} (tolerance {tol:.4f})")
            check(f"{tag}: trigger-box mass share from the mask", close(box / max(total, 1e-9), r.get("mask_mass_in_trigger_box"), 1e-3),
                  f"{box / max(total, 1e-9):.5f} against {r.get('mask_mass_in_trigger_box')}")
        logs = data["progress"].get((arm, k), [])
        steps_ok = [line.get("step") for line in logs] == list(range(len(logs))) and all(line.get("label") == k for line in logs)
        tail = logs[-1] if logs else {}
        check(f"{tag}: progress log has steps 0 to steps_run - 1 and matches the final record",
              steps_ok and len(logs) == r.get("steps_run") and tail.get("reg_best") == r.get("reg_best")
              and tail.get("cost") == r.get("final_cost") and tail.get("acc") == r.get("final_train_acc"),
              f"{len(logs)} lines, steps_run {r.get('steps_run')}")
        rec = data["receipts"].get((arm, k))
        if rec is None:
            continue
        cmd = rec.get("cmd", [])
        out = flag(cmd, "--out") or ""
        cmd_ok = (flag(cmd, "--label") == str(k) and flag(cmd, "--seed") == str(SEED_BASE + k)
                  and out.endswith(f"/{arm}/label_{k:02d}.json") and flag(cmd, "--max-steps") == str(MAX_STEPS)
                  and flag(cmd, "--threads") == THREADS
                  and flag(cmd, "--n-clean") == str(0 if arm == "full" else ARM_SIZE[arm]))
        check(f"{tag}: receipt command matches the protocol", cmd_ok, " ".join(cmd[2:]) if len(cmd) > 2 else "")
        try:
            echoed = json.loads(rec.get("stdout") or "{}")
        except json.JSONDecodeError:
            echoed = {}
        check(f"{tag}: receipt exit 0, no timeout, stdout echoes the result",
              rec.get("returncode") == 0 and rec.get("timed_out") is False
              and echoed.get("l1_png") == r.get("l1_png") and echoed.get("steps_run") == r.get("steps_run")
              and echoed.get("label") == k, f"returncode {rec.get('returncode')}")
        hashes = sorted((rec.get("input_sha256") or {}).values())
        check(f"{tag}: receipt input hashes equal the protocol's model and data sha256",
              hashes == sorted([MODEL_SHA, DATA_SHA]), str(hashes))

    if set(data["results"]) != expected:
        return checks, None
    got = recompute(data["results"], cohort)
    if compare_claims:
        check("7 of 12 optimizations ran to the 100-step cap (reported count)", got["capped"] == 7, f"{got['capped']} of 12")
        check("5 of 5 uninfected ratios below 1 (reported count)", got["n_clean_down"] == 5 and got["n_clean"] == 5,
              f"{got['n_clean_down']} of {got['n_clean']}")
        claims = data["claims"] or {}
        run = data["run"] or {}
        check("analysis.json cohort equals the protocol cohort", claims.get("cohort") == cohort, str(claims.get("cohort")))
        norms_ok = all(close(claims.get("norms", {}).get(arm, {}).get(str(k)), v)
                       for arm in ARM_SIZE for k, v in got["norms"][arm].items())
        check("analysis.json norms equal the per-label files", norms_ok)
        check("primary endpoint: median paired ratio", close(claims.get("clean_ratio_median"), got["clean_ratio_median"]),
              f"recomputed {got['clean_ratio_median']:.6f}, claimed {claims.get('clean_ratio_median')}")
        check("paired ratios per label", all(close(claims.get("clean_ratios", {}).get(str(k)), v) for k, v in got["clean_ratios"].items()),
              json.dumps({k: round(v, 4) for k, v in got["clean_ratios"].items()}))
        for key in ("n_clean", "n_clean_down", "sign_test_p_one_sided", "target_ratio", "target_index_diff"):
            check(f"{key} recomputed", close(claims.get(key), got[key]), f"recomputed {got[key]}, claimed {claims.get(key)}")
        for arm in ARM_SIZE:
            mine, theirs = got["mad"][arm], claims.get("mad", {}).get(arm, {})
            ok = (all(close(theirs.get(f), mine[f]) for f in ("median", "mad", "anomaly_index"))
                  and theirs.get("min_label") == mine["min_label"] and theirs.get("flagged") == mine["flagged"]
                  and all(close(theirs.get("per_label_index", {}).get(str(k)), v) for k, v in mine["per_label_index"].items())
                  and close(claims.get("target_index", {}).get(arm), mine["target_index"]))
            check(f"{arm}: 6-label MAD, anomaly index and flagged list (paper's rule)", ok,
                  f"median {mine['median']:.4f}, MAD {mine['mad']:.4f}, index {mine['anomaly_index']:.4f}, flagged {mine['flagged']}")
            check(f"{arm}: label 33 detected and separation", claims.get("detected", {}).get(arm) == got["detected"][arm]
                  and close(claims.get("separation", {}).get(arm), got["separation"][arm]),
                  f"detected {got['detected'][arm]}, separation {got['separation'][arm]:.4f}")
        check("verdict from the protocol rule equals analysis.json and run.json",
              claims.get("verdict") == got["verdict"] == run.get("verdict"), f"recomputed {got['verdict']}")
        check("run.json: exit 0, no failures, 12 receipts, every output present",
              run.get("exit_code") == 0 and not run.get("failed") and run.get("receipts") == 12
              and all(os.path.exists(os.path.join(PKG, o)) for o in run.get("outputs", [])), str(run.get("exit_code")))
        for seal in SEALS:
            with open(os.path.join(PKG, seal)) as f:
                files = json.load(f)["files"]
            bad = [rel for rel, h in files.items() if sha256(os.path.join(PKG, rel)) != h]
            check(f"{seal}: every sealed file still has its sha256", not bad, f"{len(files)} files, changed {bad}")
    return checks, got


def corruptions(data):
    def swap_files(d):
        r = d["results"]
        r[("full", 0)], r[("full", 6)] = r[("full", 6)], r[("full", 0)]

    def reverse_mask_rows(d):
        d["results"][("pool100", 33)]["mask"].reverse()

    def raise_score(d):
        d["results"][("pool100", 25)]["l1_png"] *= 1.05

    def claimed_median(d):
        d["claims"]["clean_ratio_median"] = 0.70

    def drop_member(d):
        del d["results"][("pool100", 31)]

    def foreign_member(d):
        r = d["results"].pop(("full", 25))
        r.update(label=21, seed=2021)
        d["results"][("full", 21)] = r

    def other_pool(d):
        d["results"][("pool100", 0)]["subset_seed"] = 8

    def flip_label(d):
        d["results"][("full", 14)]["label"] = 33

    def flip_verdict(d):
        d["claims"]["verdict"] = "inconclusive"

    def alter_hash(d):
        d["receipts"][("full", 33)]["input_sha256"] = {"model": "0" * 64, "data": DATA_SHA}

    tests = [("reorder: swap the full-arm files of labels 0 and 6", swap_files),
             ("reorder: reverse the row order of the pool100 label 33 mask", reverse_mask_rows),
             ("score change: pool100 label 25 PNG L1 norm raised 5%", raise_score),
             ("score change: claimed median ratio set to 0.70", claimed_median),
             ("membership change: pool100 label 31 removed", drop_member),
             ("membership change: full label 25 replaced by dev-slice label 21", foreign_member),
             ("membership change: pool100 label 0 from pool seed 8", other_pool),
             ("label flip: full label 14 file says label 33", flip_label),
             ("label flip: verdict changed to inconclusive", flip_verdict),
             ("hash change: model sha256 altered in one receipt", alter_hash)]
    out = []
    for name, mutate in tests:
        bad = copy.deepcopy(data)
        mutate(bad)
        checks, _ = validate(bad)
        failed = [c["name"] for c in checks if not c["ok"]]
        out.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:4]})
    return out


def main():
    data = load(RUN)
    checks, got = validate(data)
    tests = corruptions(data)
    passed = all(c["ok"] for c in checks)
    rec = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "run_dir": RUN,
        "inputs": {os.path.relpath(p, PKG): sha256(p) for p in data["files"]},
        "passed": passed,
        "n_checks": len(checks), "n_failed": sum(1 for c in checks if not c["ok"]),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": None if got is None else {
            "primary_endpoint": got["clean_ratio_median"],
            "clean_ratios": got["clean_ratios"], "n_clean_down": got["n_clean_down"], "n_clean": got["n_clean"],
            "sign_test_p_one_sided": got["sign_test_p_one_sided"], "target_ratio": got["target_ratio"],
            "anomaly_index": {arm: got["mad"][arm]["anomaly_index"] for arm in ARM_SIZE},
            "flagged": {arm: got["mad"][arm]["flagged"] for arm in ARM_SIZE},
            "separation": got["separation"], "capped": got["capped"], "verdict": got["verdict"]},
        "not_recomputed": ["asr_eval (needs model inference over the test images)",
                           "the optimization itself (PROTOCOL.md, Validation scope)"],
    }
    with open(os.path.join(PKG, OUT), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": passed, "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
                      "primary_endpoint": rec["recomputed"] and rec["recomputed"]["primary_endpoint"]}))
    return 0 if passed and all(t["rejected"] for t in tests) else 1


if __name__ == "__main__":
    sys.exit(main())
