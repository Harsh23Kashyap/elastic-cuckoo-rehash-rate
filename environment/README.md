# Environment

Fresh machine setup, from the package root:

```
cd environment
uv sync            # creates environment/.venv from uv.lock (pytest only)
cd ..
environment/.venv/bin/pytest -q tests
python3 scripts/run_baseline.py --run dev-002   # new run name; existing runs are never overwritten
```

The code needs only the Python standard library (3.12 or later). `scripts/run_extension.py` refuses to start unless results/freeze.json matches the sealed files, and refuses to write over results/extension/.
