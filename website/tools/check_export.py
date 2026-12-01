"""Check a seed-bench export against the shipped data.json. Exit 0 if every field matches, 1 otherwise.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARM_FIELDS = ("failures", "resizing_failures", "resizing_inserts")


def main():
    exp = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else next(
        p for p in (os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")) if os.path.exists(p))
    data = json.load(open(data_path))
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the shipped data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version does not match")
    known = {c["id"] for c in data["claims"]}
    ids = exp.get("claim_ids") or []
    if not ids or not set(ids) <= known:
        problems.append(f"claim ids {ids} are empty or not in data.json")
    seeds = {s["seed"]: s for s in data["seeds"]}
    for key in ("selected", "compared"):
        rec = exp.get(key) or {}
        src = seeds.get(rec.get("seed"))
        if src is None:
            problems.append(f"{key} seed {rec.get('seed')} is not an evaluation seed")
            continue
        for arm in ("fixed", "adaptive"):
            for f in ARM_FIELDS:
                if (rec.get(arm) or {}).get(f) != src[arm][f]:
                    problems.append(f"{key} seed {src['seed']} {arm} {f} differs from data.json")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(problems)} problems)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
