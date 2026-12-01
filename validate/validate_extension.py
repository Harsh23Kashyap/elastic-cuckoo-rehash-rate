"""Independent check of the sealed extension outputs.

Reads results/extension/rows.jsonl and results/extension-primary.json as data. Imports no producer code.
Recomputes the primary endpoint from PROTOCOL.md (paired t interval, t = 2.776 at 4 df), every reported
count, the row identities, the seed cohort and the input hash, then plants corruptions and confirms each
one is rejected. Writes results/extension-validation.json.
"""
import copy
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROWS = "results/extension/rows.jsonl"
PRIMARY = "results/extension-primary.json"
OUT = "results/extension-validation.json"
SEEDS = [1000, 1001, 1002, 1003, 1004]
ARMS = ["fixed", "adaptive"]
INSERTS = 13516  # PROTOCOL.md Methods
T4 = 2.776
FIELDS = ["seed", "arm", "inserts", "failures", "insert_failures", "rehash_failures", "insert_attempts",
          "rehash_attempts", "resizing_inserts", "resizing_failures"]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def mean(xs):
    return sum(xs) / len(xs)


def sd(xs):
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def recompute(rows):
    by = {(r["seed"], r["arm"]): r for r in rows}
    fixed = [by[(s, "fixed")]["failures"] for s in SEEDS]
    adapt = [by[(s, "adaptive")]["failures"] for s in SEEDS]
    diffs = [f - a for f, a in zip(fixed, adapt)]
    fm, md = mean(fixed), mean(diffs)
    half = T4 * sd(diffs) / math.sqrt(len(diffs))
    red, lo, hi = md / fm, (md - half) / fm, (md + half) / fm
    fav = sum(d > 0 for d in diffs)
    directional = max(fav, sum(d < 0 for d in diffs)) >= 4
    if lo >= 0.50 and directional:
        verdict = "supported"
    elif lo >= -0.20 and hi <= 0.20:
        verdict = "tie"
    elif red < 0:
        verdict = "refuted"
    else:
        verdict = "inconclusive"
    sec = {
        "fixed_resize_window_share": {str(s): [by[(s, "fixed")]["resizing_failures"], by[(s, "fixed")]["failures"]] for s in SEEDS},
        "fixed_resize_window_share_pooled": round(sum(by[(s, "fixed")]["resizing_failures"] for s in SEEDS) / sum(fixed), 4),
        "resize_inserts": {a: [by[(s, a)]["resizing_inserts"] for s in SEEDS] for a in ARMS},
        "rehash_attempts": {a: [by[(s, a)]["rehash_attempts"] for s in SEEDS] for a in ARMS},
        "insert_attempts": {a: [by[(s, a)]["insert_attempts"] for s in SEEDS] for a in ARMS},
    }
    prim = {"n_pairs": len(diffs), "fixed_failures": fixed, "adaptive_failures": adapt, "paired_differences": diffs,
            "fixed_mean": fm, "adaptive_mean": mean(adapt), "mean_difference": md, "sd_difference": round(sd(diffs), 3),
            "half_width": round(half, 3), "precision_floor": round(0.10 * fm, 3),
            "precision_floor_met": half <= 0.10 * fm, "value": round(red, 4), "ci95": [round(lo, 4), round(hi, 4)],
            "pairs_favouring_adaptive": fav, "verdict": verdict}
    return prim, sec


def check(rows, raw, primary):
    """Return a list of {name, ok, detail}; every check must pass."""
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    add("input hash matches the hash recorded by the analysis", sha(raw) == primary["input_sha256"][ROWS], sha(raw))
    add("10 rows, every row has exactly the protocol fields", len(rows) == 10 and all(sorted(r) == sorted(FIELDS) for r in rows),
        f"{len(rows)} rows")
    order = [(r.get("seed"), r.get("arm")) for r in rows]
    add("cohort and order: seeds 1000 to 1004, fixed then adaptive per seed, no duplicates",
        order == [(s, a) for s in SEEDS for a in ARMS], str(order))
    if len(rows) != 10 or order != [(s, a) for s in SEEDS for a in ARMS]:
        return out
    add("inserts per trial equal 13516", all(r["inserts"] == INSERTS for r in rows))
    add("failures = insert_failures + rehash_failures", all(r["failures"] == r["insert_failures"] + r["rehash_failures"] for r in rows))
    add("0 <= resizing_failures <= failures", all(0 <= r["resizing_failures"] <= r["failures"] for r in rows))
    add("insert_failures <= inserts", all(r["insert_failures"] <= r["inserts"] for r in rows))
    add("insert_attempts >= inserts (at least one attempt per insert)", all(r["insert_attempts"] >= r["inserts"] for r in rows))
    add("fixed arm resize lasts 8192 inserts (one step per insert over 8192 old slots)",
        all(r["resizing_inserts"] == 8192 for r in rows if r["arm"] == "fixed"))
    add("adaptive arm resize shorter than fixed", all(r["resizing_inserts"] < 8192 for r in rows if r["arm"] == "adaptive"))
    prim, sec = recompute(rows)
    rp = primary["primary"]
    for k, v in prim.items():
        rv = rp.get(k)
        ok = math.isclose(rv, v, abs_tol=1e-9) if isinstance(v, float) and not isinstance(v, bool) else rv == v
        add(f"primary.{k} recomputed equals reported", ok, f"recomputed {v}, reported {rv}")
    add("primary.t is 2.776 and target 0.50", rp.get("t") == T4 and rp.get("target") == 0.5)
    for k, v in sec.items():
        add(f"secondary.{k} recomputed equals reported", primary["secondary"].get(k) == v, f"recomputed {v}")
    return out


def run(raw, primary):
    try:
        rows = [json.loads(line) for line in raw.decode().splitlines() if line.strip()]
    except (ValueError, UnicodeDecodeError) as e:
        return [{"name": "parse", "ok": False, "detail": str(e)}]
    return check(rows, raw, primary)


def passes(raw, primary):
    return all(c["ok"] for c in run(raw, primary))


def dump(rows):
    return "".join(json.dumps(r) + "\n" for r in rows).encode()


def corruptions(raw, primary):
    rows = [json.loads(line) for line in raw.decode().splitlines() if line.strip()]
    tests = []

    def mutate(name, fn, rehash=False):
        rs = copy.deepcopy(rows)
        fn(rs)
        bad = dump(rs)
        prim = copy.deepcopy(primary)
        if rehash:  # an attacker who also rewrites the recorded hash: semantic checks must still catch it
            prim["input_sha256"][ROWS] = sha(bad)
        tests.append({"name": name + (" (recorded hash also rewritten)" if rehash else ""), "rejected": not passes(bad, prim)})

    def reorder(rs):
        rs[0], rs[1] = rs[1], rs[0]

    def score_change(rs):
        rs[2]["failures"] += 1
        rs[2]["insert_failures"] += 1

    def drop_row(rs):
        del rs[9]

    def swap_member(rs):
        rs[8]["seed"] = 5
        rs[9]["seed"] = 5

    def label_flip(rs):
        rs[4]["arm"], rs[5]["arm"] = rs[5]["arm"], rs[4]["arm"]

    def identity_break(rs):
        rs[6]["rehash_failures"] += 3

    for name, fn in [("reorder two rows", reorder), ("score change on one trial", score_change),
                     ("membership change: drop a trial", drop_row), ("membership change: dev seed substituted", swap_member),
                     ("label flip between arms of one seed", label_flip), ("count identity broken", identity_break)]:
        mutate(name, fn)
        mutate(name, fn, rehash=True)
    return tests


def main():
    raw = open(os.path.join(PKG, ROWS), "rb").read()
    praw = open(os.path.join(PKG, PRIMARY), "rb").read()
    primary = json.loads(praw)
    checks = run(raw, primary)
    tests = corruptions(raw, primary)
    rows = [json.loads(line) for line in raw.decode().splitlines() if line.strip()]
    prim, _ = recompute(rows)
    rec = {"validator": "validate/validate_extension.py",
           "inputs": {ROWS: sha(raw), PRIMARY: sha(praw)},
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests,
           "recomputed": {"primary_endpoint": prim["value"], "ci95": prim["ci95"], "verdict": prim["verdict"],
                          "fixed_mean": prim["fixed_mean"], "adaptive_mean": prim["adaptive_mean"]},
           "not_checked": "the walk itself: no independent reimplementation of insertion was written (quick depth)"}
    path = os.path.join(PKG, OUT)
    with open(path, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "checks": f"{sum(c['ok'] for c in checks)} of {len(checks)}",
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
                      "recomputed": rec["recomputed"]}))
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"], file=sys.stderr)


if __name__ == "__main__":
    main()
