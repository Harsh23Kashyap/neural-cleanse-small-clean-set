"""Check a comparison exported from the mask bench against the bundled data.json. Exit 0 only if every field matches."""
import hashlib
import json
import os
import sys
from datetime import datetime

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ARM_KEYS = ("l1_png", "steps_run", "max_steps", "capped", "flagged", "mask_hex", "mask_sha256")


def bundled_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            with open(path) as f:
                return json.load(f), rel
    raise SystemExit("FAIL no bundled data.json (run npm run build)")


def check(export, data):
    problems = []
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("bundled data.json does not match its own sha256")
    for key, want in (("schema", 1), ("package_version", data["package_version"]), ("data_sha256", data["data_sha256"]), ("kind", "mask-comparison")):
        if export.get(key) != want:
            problems.append(f"{key} is {export.get(key)!r}, expected {want!r}")
    try:
        datetime.fromisoformat(str(export.get("exported_at", "")).replace("Z", "+00:00"))
    except ValueError:
        problems.append("exported_at is not an ISO timestamp")
    case = next((c for c in data["cases"] if c["label"] == export.get("label")), None)
    if case is None:
        return problems + [f"label {export.get('label')!r} is not in the cohort"]
    known = {c["id"] for c in data["claims"]}
    if export.get("claim_ids") != case["claim_ids"] or not set(case["claim_ids"]) <= known:
        problems.append("claim_ids do not match the case")
    for key in ("infected", "ratio_text"):
        if export.get(key) != case[key]:
            problems.append(f"{key} differs from the data")
    arms = export.get("arms") or {}
    if set(arms) != set(case["arms"]):
        problems.append("arms differ from the data")
    for arm, want in case["arms"].items():
        got = arms.get(arm) or {}
        for key in ARM_KEYS:
            if got.get(key) != want[key]:
                problems.append(f"{arm}.{key} differs from the data")
        if hashlib.sha256(str(got.get("mask_hex", "")).encode()).hexdigest() != got.get("mask_sha256"):
            problems.append(f"{arm}: mask_sha256 does not match mask_hex")
    return problems


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 check_export.py <exported.json>")
    with open(sys.argv[1]) as f:
        export = json.load(f)
    data, rel = bundled_data()
    problems = check(export, data)
    for p in problems:
        print("FAIL", p)
    print(f"export check {'FAIL' if problems else 'PASS'}: label {export.get('label')} against website/{rel}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
