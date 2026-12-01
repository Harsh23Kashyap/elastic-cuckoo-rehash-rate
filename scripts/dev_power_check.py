"""Discriminating-power check on development seeds 0 to 4 (2-ary elastic, k = 4, rt 0.6 vs 0.4)."""
import json
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import ecuckoo  # noqa: E402

out = {}
for rt in (0.6, 0.4):
    rows = []
    for s in range(5):
        b = ecuckoo.fill_elastic(2, 4096, s, rt, 4, 32, rt + 1.05, 0.05)
        ins = sum(v[5] for v in b.values())
        fail = sum(v[6] for v in b.values())
        early = sum(v[6] for k, v in b.items() if rt - 1e-9 <= k * 0.05 < rt + 0.2 - 1e-9)
        rows.append({"seed": s, "resizing_inserts": ins, "failures": fail, "early_failures": early,
                     "rate_per_1000": 1000 * fail / ins})
    rates = [r["rate_per_1000"] for r in rows]
    out[str(rt)] = {"rows": rows, "mean": statistics.mean(rates), "sd": statistics.stdev(rates)}
print(json.dumps(out, indent=1))
