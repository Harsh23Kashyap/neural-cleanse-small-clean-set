"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import math
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = os.path.join(PKG, "results", "extension-amend-1")
ARMS = ("full", "pool100")
TRIGGER = (27, 31)


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(path):
    with open(path) as f:
        return json.load(f)


def mask_levels(mask):
    """8-bit levels of the stored mask, the representation whose sum over 255 is the PNG L1 norm."""
    return [min(255, max(0, math.floor(v * 255))) for row in mask for v in row]


def build_case(label, analysis, claims):
    arms = {}
    for arm in ARMS:
        rec = load(os.path.join(RUN, arm, f"label_{label:02d}.json"))
        assert rec["label"] == label and len(rec["mask"]) == 32 and all(len(r) == 32 for r in rec["mask"])
        levels = mask_levels(rec["mask"])
        assert abs(sum(levels) / 255 - rec["l1_png"]) <= 3 / 255, f"label {label} {arm}: levels do not sum to the PNG L1 norm"
        assert abs(analysis["norms"][arm][str(label)] - rec["l1_png"]) < 1e-9
        hexmask = "".join(f"{v:02x}" for v in levels)
        arms[arm] = {
            "l1_png": rec["l1_png"],
            "steps_run": rec["steps_run"],
            "max_steps": rec["max_steps"],
            "capped": rec["steps_run"] >= rec["max_steps"],
            "flagged": label in analysis["mad"][arm]["flagged"],
            "mask_hex": hexmask,
            "mask_sha256": hashlib.sha256(hexmask.encode()).hexdigest(),
        }
    infected = label == 33
    ratio = analysis["target_ratio"] if infected else analysis["clean_ratios"][str(label)]
    case = {"label": label, "infected": infected, "ratio": ratio, "ratio_text": f"{ratio:.3f}", "arms": arms,
            "claim_ids": ["C3", "C5", "C7", "C9"] if infected else ["C2", "C5", "C9"]}
    source = claims["C3" if infected else "C2"]["display_values"]
    assert case["ratio_text"] in source, f"label {label}: ratio {case['ratio_text']} not in the claim"
    if infected:
        case["norm_text"] = {arm: f"{arms[arm]['l1_png']:.3f}" for arm in ARMS}
        assert all(v in claims["C3"]["display_values"] for v in case["norm_text"].values())
        mass = {arm: load(os.path.join(RUN, arm, "label_33.json"))["mask_mass_in_trigger_box"] for arm in ARMS}
        case["box_share_text"] = {arm: f"{100 * mass[arm]:.2f}" for arm in ARMS}
        assert all(v in claims["C7"]["display_values"] for v in case["box_share_text"].values())
    return case


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join(PKG, "results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claim_list = load(os.path.join(PKG, "claims.json"))["claims"]
    claims = {c["id"]: c for c in claim_list}
    analysis = load(os.path.join(RUN, "analysis.json"))
    assert analysis["verdict"] == "supported" and analysis["cohort"] == [33, 0, 6, 14, 25, 31]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values", "label")} for c in claim_list],
        "verdict": analysis["verdict"],
        "trigger_box": list(TRIGGER),
        "cases": [build_case(label, analysis, claims) for label in analysis["cohort"]],
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
