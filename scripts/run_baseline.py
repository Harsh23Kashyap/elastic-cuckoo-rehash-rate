"""Development-slice baseline for Figures 4 and 13. Writes results/baseline/<run>/ and refuses to overwrite it."""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import ecuckoo  # noqa: E402

BIN = 0.05
SIZE = 4096
SEEDS = range(0, 5)
ATTEMPTS = 32


def merge(acc, bins):
    for k, v in bins.items():
        a = acc.setdefault(k, [0] * len(v))
        for i, x in enumerate(v):
            a[i] += x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="dev-001")
    args = ap.parse_args()
    out = os.path.join(PKG, "results", "baseline", args.run)
    os.makedirs(out, exist_ok=False)
    started = time.time()
    fig4 = {}
    for d in (2, 3, 4, 8):
        acc = {}
        for s in SEEDS:
            merge(acc, ecuckoo.fill_regular(d, SIZE, s, ATTEMPTS, 0.99, BIN))
        fig4[d] = {round(k * BIN, 2): {"inserts": v[0], "mean_attempts": v[1] / v[0], "failure_fraction": v[2] / v[0]}
                   for k, v in sorted(acc.items())}
    fig13 = {}
    for k_factor in (4, 256):
        acc = {}
        for s in SEEDS:
            merge(acc, ecuckoo.fill_elastic(3, SIZE, s, 0.6, k_factor, ATTEMPTS, 2.0, BIN))
        fig13[k_factor] = {round(k * BIN, 2): {
            "inserts": v[0], "insert": v[1] / v[0], "rehash": v[3] / v[0], "total": (v[1] + v[3]) / v[0],
            "failures": v[2] + v[4], "resizing_fraction": v[5] / v[0]} for k, v in sorted(acc.items())}
    rec = {"seeds": list(SEEDS), "size_per_way": SIZE, "attempt_cap": ATTEMPTS, "bin_width": BIN,
           "seconds": round(time.time() - started, 2), "fig4": fig4, "fig13": fig13}
    with open(os.path.join(out, "baseline.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"out": os.path.relpath(out, PKG), "seconds": rec["seconds"]}))


if __name__ == "__main__":
    main()
