"""Clean rerun: replay the 12 worker commands recorded in the attempt 2 receipts into results/rerun-1/, bytecode and caches off."""
import gzip
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

SOURCE = os.path.join(PKG, "results", "extension-amend-1")
RUN = os.path.join(PKG, "results", "rerun-1")
NO_CACHE = os.path.join(RUN, "no-cache")  # must still be absent after the run
SEALS = ("results/freeze.json", "results/freeze-amendment-1.json")
REPO = os.path.join(PKG, "..", "..", "cache", "neural-cleanse-sp19", "repo")
INPUTS = (os.path.join(REPO, "models", "gtsrb_bottom_right_white_4_target_33.h5"), os.path.join(REPO, "data", "gtsrb_dataset_int.h5"))


def clean_env():
    env = dict(os.environ)
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=NO_CACHE, XDG_CACHE_HOME=NO_CACHE,
               TORCH_HOME=NO_CACHE, TORCHINDUCTOR_CACHE_DIR=NO_CACHE, PYTHONNOUSERSITE="1")
    return env


def jobs():
    out = []
    receipts = os.path.join(SOURCE, "receipts")
    for name in sorted(os.listdir(receipts)):
        with gzip.open(os.path.join(receipts, name), "rt") as f:
            cmd = list(json.load(f)["cmd"])
        old = cmd[cmd.index("--out") + 1]
        arm = os.path.basename(os.path.dirname(old))
        cmd[cmd.index("--out") + 1] = os.path.join(RUN, arm, os.path.basename(old))
        out.append((name, [cmd[0], "-B"] + cmd[1:]))
    return out


def main():
    problems = [p for seal in SEALS for p in integrity.check_seal(PKG, seal)]
    if os.path.exists(RUN):
        problems.append("refusing to overwrite results/rerun-1")
    if problems:
        sys.exit("rerun_clean refused: " + "; ".join(problems))
    todo = jobs()
    os.makedirs(os.path.join(RUN, "receipts"))
    for arm in ("full", "pool100"):
        os.makedirs(os.path.join(RUN, arm))
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    env = clean_env()

    def one(job):
        name, cmd = job
        rec = integrity.run_with_receipt(cmd, os.path.join(RUN, "receipts", name), timeout=3600, env=env, inputs=INPUTS)
        return {"receipt": name, "returncode": rec["returncode"], "cmd": cmd}

    with ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(one, todo))
    with integrity.open_new(os.path.join(RUN, "run.json")) as f:
        json.dump({"started": started, "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "jobs": results,
                   "no_cache_dir_created": os.path.exists(NO_CACHE), "concurrency": 4}, f, indent=1)
    print(json.dumps({"failed": [r for r in results if r["returncode"] != 0]}))


if __name__ == "__main__":
    main()
