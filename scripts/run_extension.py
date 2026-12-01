"""Sealed extension run: 2-ary elastic cuckoo, rt 0.6, k 4, fixed one-step rehash vs the adaptive rule.

Checks the seal, refuses to overwrite results/extension/, writes one JSONL row per (seed, arm).
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)
import ecuckoo  # noqa: E402
from prt import integrity  # noqa: E402

SEEDS = range(1000, 1005)
D, SIZE, RT, K, ATTEMPTS, OCC_MAX, BIN = 2, 4096, 0.6, 4, 32, 1.65, 0.05
ARMS = {"fixed": False, "adaptive": True}


def trial(seed, adaptive):
    bins = ecuckoo.fill_elastic(D, SIZE, seed, RT, K, ATTEMPTS, OCC_MAX, BIN, adaptive=adaptive)
    tot = [sum(v[i] for v in bins.values()) for i in range(7)]
    return {"inserts": tot[0], "failures": tot[2] + tot[4], "insert_failures": tot[2], "rehash_failures": tot[4],
            "insert_attempts": tot[1], "rehash_attempts": tot[3], "resizing_inserts": tot[5], "resizing_failures": tot[6]}


def main(out_dir=None):
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    out_dir = out_dir or os.path.join(PKG, "results", "extension")
    os.makedirs(out_dir, exist_ok=False)
    rows_path = os.path.join(out_dir, "rows.jsonl")
    with integrity.open_new(rows_path):
        pass
    started = time.time()
    for seed in SEEDS:
        for arm, adaptive in ARMS.items():
            rec = {"seed": seed, "arm": arm, **trial(seed, adaptive)}
            integrity.append_progress(rows_path, rec)
    with integrity.open_new(os.path.join(out_dir, "done.json")) as f:
        json.dump({"seeds": list(SEEDS), "seconds": round(time.time() - started, 2)}, f)


if __name__ == "__main__":
    main()
