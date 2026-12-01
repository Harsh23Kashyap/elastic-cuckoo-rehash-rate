"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "extension", "rows.jsonl"))]
    by_key = {(r["seed"], r["arm"]): r for r in rows}
    if len(data["seeds"]) * 2 != len(rows):
        problems.append("seed count differs from rows.jsonl")
    for s in data["seeds"]:
        for arm in ("fixed", "adaptive"):
            src = by_key.get((s["seed"], arm))
            for k, v in s[arm].items():
                if src is None or src[k] != v:
                    problems.append(f"seed {s['seed']} {arm} {k} differs from rows.jsonl")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
