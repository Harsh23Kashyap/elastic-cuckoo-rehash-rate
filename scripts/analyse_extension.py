"""Primary endpoint and secondary measures from results/extension/rows.jsonl, as PROTOCOL.md Analysis plan defines them.

Writes results/extension-primary.json; refuses to overwrite.
"""
import json
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

T4 = 2.776
rows_path = os.path.join(PKG, "results", "extension", "rows.jsonl")
rows = [json.loads(line) for line in open(rows_path)]
by = {(r["seed"], r["arm"]): r for r in rows}
seeds = sorted({r["seed"] for r in rows})
fixed = [by[(s, "fixed")]["failures"] for s in seeds]
adapt = [by[(s, "adaptive")]["failures"] for s in seeds]
diffs = [f - a for f, a in zip(fixed, adapt)]
n = len(diffs)
fixed_mean = statistics.mean(fixed)
mean_diff = statistics.mean(diffs)
sd = statistics.stdev(diffs)
half = T4 * sd / math.sqrt(n)
red, lo, hi = mean_diff / fixed_mean, (mean_diff - half) / fixed_mean, (mean_diff + half) / fixed_mean
favour_adaptive = sum(d > 0 for d in diffs)
directional = max(favour_adaptive, sum(d < 0 for d in diffs)) >= 4
if lo >= 0.50 and directional:
    verdict = "supported"
elif -0.20 <= lo and hi <= 0.20:
    verdict = "tie"
elif red < 0:
    verdict = "refuted"
else:
    verdict = "inconclusive"
out = {
    "primary": {"name": "reduction in total failures per trial, (fixed - adaptive) / fixed mean", "n_pairs": n,
                "fixed_failures": fixed, "adaptive_failures": adapt, "paired_differences": diffs,
                "fixed_mean": fixed_mean, "adaptive_mean": statistics.mean(adapt), "mean_difference": mean_diff,
                "sd_difference": round(sd, 3), "t": T4, "half_width": round(half, 3),
                "precision_floor": round(0.10 * fixed_mean, 3), "precision_floor_met": half <= 0.10 * fixed_mean,
                "value": round(red, 4), "ci95": [round(lo, 4), round(hi, 4)], "target": 0.50,
                "pairs_favouring_adaptive": favour_adaptive, "verdict": verdict},
    "secondary": {
        "fixed_resize_window_share": {str(s): [by[(s, "fixed")]["resizing_failures"], by[(s, "fixed")]["failures"]] for s in seeds},
        "fixed_resize_window_share_pooled": round(sum(by[(s, "fixed")]["resizing_failures"] for s in seeds) / sum(fixed), 4),
        "resize_inserts": {arm: [by[(s, arm)]["resizing_inserts"] for s in seeds] for arm in ("fixed", "adaptive")},
        "rehash_attempts": {arm: [by[(s, arm)]["rehash_attempts"] for s in seeds] for arm in ("fixed", "adaptive")},
        "insert_attempts": {arm: [by[(s, arm)]["insert_attempts"] for s in seeds] for arm in ("fixed", "adaptive")},
    },
    "input_sha256": {"results/extension/rows.jsonl": integrity.sha256_file(rows_path)},
}
with integrity.open_new(os.path.join(PKG, "results", "extension-primary.json")) as f:
    json.dump(out, f, indent=1)
print(json.dumps(out["primary"], indent=1))
print("window share pooled", out["secondary"]["fixed_resize_window_share_pooled"])
