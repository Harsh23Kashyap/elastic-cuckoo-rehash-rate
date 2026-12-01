# Exposure ledger

Every seed range that was looked at, and when. Evaluation seeds are never used before the seal.

| Date | Seeds | Use | Settings |
|---|---|---|---|
| 2026-12-01 | 0 (one trial) | smoke test of src/ecuckoo.py before BASELINE_FIDELITY.md was written: 3-ary rt 0.6 k 4, 2-ary rt 0.6 and 0.4 k 4, 2048 slots per way | development |
| 2026-12-01 | 0 to 4 | baseline run dev-001 (Figures 4 and 13), receipt results/baseline/dev-001/baseline.json, log results/baseline/dev-001.log | development |
| 2026-12-01 | 0 to 4 | discriminating-power check, 2-ary elastic k 4, rt 0.6 vs 0.4, results/baseline/dev-power-check.json | development |
| 2026-12-01 | 0 to 4 | 2-ary elastic rt 0.6 k 4, fixed vs adaptive rehash, results/baseline/dev-adaptive-check.json and dev-window-share.txt | development |
| 2026-12-01 19:26 | 1000 to 1004 | sealed evaluation run extension-run-1 (one attempt, exit 0), results/extension/rows.jsonl, receipt results/receipts/extension-run-1.json.gz | evaluation, now exposed |
