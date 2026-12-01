# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-01 before any baseline run. Verdict was added after the run.

## Reported

Skarlatos, Kokolis, Xu, Torrellas, Elastic Cuckoo Page Tables, ASPLOS 2020. The authors release no figure outputs, logs or scripts, so this is a run of the smallest baseline that shows the reported ordering, not a replay.

- Figure 4 (Section 2.3, page 4), regular d-ary cuckoo hashing, failure after 32 attempts. Text: average attempts deteriorate after occupancy 0.5 for 2-ary and after about 0.7 for 3, 4 and 8-ary; 2-ary failures are nonzero after 0.5; 3, 4 and 8-ary failures appear only after 0.8. Plot reading: 2-ary failure probability about 0.78 near occupancy 0.9.
- Figure 13 (Section 8.1, page 11), 3-ary, rt = 0.6, k = 4, BLAKE hashing. Text: no insertion failure occurs; Elastic Rehash jumps at rt and falls to 0 when the resize ends near occupancy 1.6; Elastic Total peaks at the start of the resize and goes down to 1 after it. Plot reading (approximate, from a 200 dpi render): Elastic Total peak about 5.8 near occupancy 0.75, Elastic Insert peak about 3.6, Elastic Rehash peak about 2.2, Elastic Total about 2 just before 1.6 and 1 after; regular 3-ary attempts pass 9 before 0.8.

## Ours

- Python reimplementation, src/ecuckoo.py, standard library only (hashlib.blake2b keyed per way, 8-byte digest masked to the way size). Keys from Python's seeded Mersenne Twister, not x86 rdrand.
- Table size: 4096 slots per way (12288 slots for 3-ary). The paper states size does not matter.
- Attempt cap 32 (paper text); the C code uses 64.
- One rehash step per insert (C code `swaps` = 1); a step advances one random unfinished way's pointer by one slot and reinserts the element there with a random walk (C code `priority` = 0).
- Start way chosen uniformly. The C code's regular `insert` never starts in way 0 (its loop rejects the initial value 0); not copied.
- Multiplicative factor: the paper states k = 4. The C code ignores the `scale` argument when the hash is blake2 and uses 256. Both are run: k = 4 as the paper's stated setting and k = 256 as the code's setting. The k = 256 arm was added after a one-trial smoke test (seed 0, 2048 slots per way, logged in results/exposure-ledger.md) showed k = 4 attempts staying near 1.8 after the resize; that test is disclosed here because it came before this file.
- Development slice: seeds 0 to 4 (5 trials per arm), occupancy bins of width 0.05.

## Tolerance

Fixed before running. Plot readings carry about plus or minus 0.3 attempts and plus or minus 0.05 occupancy of reading error.

1. Ordering (Figure 4): at every bin from 0.55 to 0.9, mean attempts and failure fraction order 2-ary above 3-ary; 2-ary failure fraction above 0 at some bin at or below 0.6; 3, 4 and 8-ary failure fraction 0 in every bin below 0.8.
2. Figure 13, 3-ary elastic: zero insertion failures over all 5 trials; Elastic Rehash 0 before rt and 0 after the resize ends; resize end within 1.6 plus or minus 0.05.
3. Figure 13 peaks: Elastic Total peak within 5.8 plus or minus 1.0; Elastic Insert peak within 3.6 plus or minus 0.6; Elastic Rehash peak within 2.2 plus or minus 0.5.
4. Figure 13 tail: mean Elastic Total in the bins from 1.65 to 1.95 within 1.0 plus or minus 0.2.

A setting passes if items 1 to 4 hold. If k = 4 fails item 4 and k = 256 passes it, that is recorded as a discrepancy between the stated k and the plotted curve, not fixed by tuning.

## Verdict

Run dev-001, seeds 0 to 4, 13.76 s, through `prt heavy`; output results/baseline/dev-001/baseline.json. Status: actual local execution, development slice only.

| Item | k = 4 | k = 256 |
|---|---|---|
| 1 Ordering, Figure 4 | partial (see below) | same run |
| 2 No failures, Rehash zero outside the resize | fail: 3 failures in 5 x 24576 inserts | fail: 2 failures in 5 x 24576 inserts |
| 2 Resize end | pass: last resizing bin 1.55 | pass: last resizing bin 1.55 |
| 3 Peaks (Total, Insert, Rehash) | pass: 5.95 at 0.75, 3.58, 2.41 | pass: 5.78 at 0.70, 3.58, 2.20 |
| 4 Tail mean, bins 1.65 to 1.95 | fail: 2.03 | pass: 1.007 |

Item 1 detail: 2-ary attempts and failure fraction sit above 3-ary in every bin from 0.55 to 0.9 (pass); 2-ary failure fraction is 0.004 at 0.45 and 0.173 at 0.6 (pass). 3, 4 and 8-ary are not failure-free below 0.8: 3-ary failure fraction is 0.001 at 0.65, 0.005 at 0.70 and 0.034 at 0.75; 4-ary is 0.003 at 0.75; 8-ary is 0 below 0.8 (fail for 3 and 4-ary). Item 2 detail: the 0.55 bin shows Elastic Rehash 0.0016 because the resize starts at the first insert above 0.6 and the bin index of 0.6 rounds down to the 0.55 bin; this is a binning artifact, one insert per trial.

Decision: the ordering and the peak sizes of Figure 13 reproduce at both k values. The post-resize drop to 1 attempt reproduces only at k = 256, the C code's value under blake2, not at the stated k = 4; at k = 4 the new table sits at occupancy 0.4 after the resize and attempts stay near the 3-ary value at 0.4 (1.90 in our Figure 4 run). Failures start earlier than the text states (3-ary from 0.65 with a 32-attempt cap), and 3-ary elastic is not failure-free (2 or 3 per 5 trials). Possible causes, not tested here: the paper may count failure at 64 attempts as the code does, and our tables are 4096 slots per way. These are recorded as discrepancies, not tuned away. The extension uses k = 4, the paper's stated hardware setting, and measures failures only as counts within each arm.
