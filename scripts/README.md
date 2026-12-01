# scripts

- `run_baseline.py --run <name>`: Figures 4 and 13 on development seeds 0 to 4; writes results/baseline/<name>/ and refuses to overwrite.
- `dev_power_check.py`: development-seed check used to size the evaluation (n = 5).
- `run_extension.py`: the sealed extension run (2-ary, rt 0.6, k 4, fixed versus adaptive); checks results/freeze.json first and refuses to overwrite results/extension/.
- `run_with_receipt.py <name>`: calls run_extension.py once and keeps a gzip receipt in results/receipts/.
- `analyse_extension.py`: primary endpoint and secondary measures as PROTOCOL.md defines them; writes results/extension-primary.json.
