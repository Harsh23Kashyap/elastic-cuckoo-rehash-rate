"""Compare the clean rerun (results/rerun-1/, results/baseline/rerun-1/) with the original outputs.

PROTOCOL.md Rerun tolerance: every count in rows.jsonl must match exactly. The baseline is compared exactly too,
except its wall-clock field. Imports no producer code. Writes results/rerun.json (refuses to overwrite).
"""
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_rows(rel):
    return [json.loads(line) for line in open(os.path.join(PKG, rel)) if line.strip()]


def flatten(obj, prefix=""):
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            out.update(flatten(v, f"{prefix}.{k}" if prefix else str(k)))
        return out
    if isinstance(obj, list):
        out = {}
        for i, v in enumerate(obj):
            out.update(flatten(v, f"{prefix}[{i}]"))
        return out
    return {prefix: obj}


def diff(a, b, label, excluded=()):
    fa, fb = flatten(a), flatten(b)
    keys = sorted(set(fa) | set(fb))
    out = [{"field": f"{label}:{k}", "original": fa.get(k), "rerun": fb.get(k)}
           for k in keys if k not in excluded and fa.get(k) != fb.get(k)]
    return out, len([k for k in keys if k not in excluded])


def main():
    differences, n_fields = [], 0
    orig, new = load_rows("results/extension/rows.jsonl"), load_rows("results/rerun-1/extension/rows.jsonl")
    d, n = diff(orig, new, "results/extension/rows.jsonl")
    differences += d
    n_fields += n
    ob = json.load(open(os.path.join(PKG, "results/baseline/dev-001/baseline.json")))
    nb = json.load(open(os.path.join(PKG, "results/baseline/rerun-1/baseline.json")))
    d, n = diff(ob, nb, "results/baseline/dev-001/baseline.json", excluded=("seconds",))
    differences += d
    n_fields += n
    rec = {
        "label": "clean rerun",
        "environment": ("same locked environment (environment/.venv from uv.lock, Python 3.13.14), no rebuild; "
                        "python -B, PYTHONDONTWRITEBYTECODE=1, empty PYTHONPYCACHEPREFIX so no existing bytecode is read, "
                        "PYTHONNOUSERSITE=1, env -i with a minimal PATH; original extension ran under system python3"),
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env -i HOME=$HOME PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 PYTHONHASHSEED=0 PYTHONPYCACHEPREFIX=<pkg>/results/rerun-1/empty-pycache-prefix <pkg>/environment/.venv/bin/python -B -c \"import sys; sys.path.insert(0, '<pkg>/scripts'); import run_extension; run_extension.main('<pkg>/results/rerun-1/extension')\"",
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env -i (same variables) <pkg>/environment/.venv/bin/python -B <pkg>/scripts/run_baseline.py --run rerun-1",
            "python3 -B validate/compare_rerun.py",
        ],
        "methods_rerun": ["extension fixed arm (control), seeds 1000 to 1004", "extension adaptive arm, seeds 1000 to 1004",
                          "baseline Figure 4 regular cuckoo d 2, 3, 4, 8, seeds 0 to 4",
                          "baseline Figure 13 3-ary elastic k 4 and k 256, seeds 0 to 4"],
        "compared": ["results/extension/rows.jsonl: every field of all 10 rows",
                     "results/baseline/dev-001/baseline.json: every field except seconds"],
        "fields_compared": n_fields,
        "excluded_fields": ["done.json seconds", "baseline.json seconds"],
        "tolerances": {"all compared fields": "exact (PROTOCOL.md Rerun tolerance)"},
        "matched": not differences,
        "differences": differences,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "fields_compared": n_fields, "differences": len(differences)}))


if __name__ == "__main__":
    main()
