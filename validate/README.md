# validate

Written separately from the producer code and imports none of it.

- `validate_extension.py`: reads results/extension/rows.jsonl and results/extension-primary.json as data, recomputes the paired t interval, the verdict and every per-seed count, and runs 12 planted corruptions. Writes results/extension-validation.json and refuses to overwrite it.
- `compare_rerun.py`: compares the original runs with results/rerun-1/ and results/baseline/rerun-1/ field by field (timings excluded). Writes results/rerun.json and refuses to overwrite it.
