"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
RUN = os.path.join(PKG, "results", "extension-amend-1")


def load(path):
    with open(path) as f:
        return json.load(f)


def main():
    data = load(DIST)
    claims = {c["id"]: c for c in load(os.path.join(PKG, "claims.json"))["claims"]}
    analysis = load(os.path.join(RUN, "analysis.json"))
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "display_values", "label")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    if data["verdict"] != analysis["verdict"]:
        problems.append("verdict differs from analysis.json")
    if [c["label"] for c in data["cases"]] != analysis["cohort"]:
        problems.append("case labels differ from the cohort")
    for case in data["cases"]:
        label = case["label"]
        ratio = analysis["target_ratio"] if label == 33 else analysis["clean_ratios"][str(label)]
        if case["ratio"] != ratio or case["ratio_text"] != f"{ratio:.3f}":
            problems.append(f"label {label}: ratio differs from analysis.json")
        if case["infected"] != (label == 33):
            problems.append(f"label {label}: infected flag wrong")
        for cid in case["claim_ids"]:
            if cid not in claims:
                problems.append(f"label {label}: claim id {cid} unknown")
        for arm, a in case["arms"].items():
            rec = load(os.path.join(RUN, arm, f"label_{label:02d}.json"))
            levels = [min(255, max(0, math.floor(v * 255))) for row in rec["mask"] for v in row]
            hexmask = "".join(f"{v:02x}" for v in levels)
            expect = {"l1_png": rec["l1_png"], "steps_run": rec["steps_run"], "max_steps": rec["max_steps"],
                      "capped": rec["steps_run"] >= rec["max_steps"], "flagged": label in analysis["mad"][arm]["flagged"],
                      "mask_hex": hexmask, "mask_sha256": hashlib.sha256(hexmask.encode()).hexdigest()}
            for key, value in expect.items():
                if a.get(key) != value:
                    problems.append(f"label {label} {arm}: {key} differs from results")
            if a["l1_png"] != analysis["norms"][arm][str(label)]:
                problems.append(f"label {label} {arm}: norm differs from analysis.json")
        if label == 33:
            for arm in case["arms"]:
                rec = load(os.path.join(RUN, arm, "label_33.json"))
                if case["norm_text"][arm] != f"{rec['l1_png']:.3f}" or case["box_share_text"][arm] != f"{100 * rec['mask_mass_in_trigger_box']:.2f}":
                    problems.append(f"label 33 {arm}: displayed text differs from results")
    capped = sum(a["capped"] for case in data["cases"] for a in case["arms"].values())
    if str(capped) not in claims["C9"]["display_values"]:
        problems.append(f"capped run count {capped} does not match claim C9")
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
