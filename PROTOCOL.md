# Protocol: adaptive versus fixed rehash rate in 2-ary elastic cuckoo hashing

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal`. Evaluation seeds 1000 to 1004 have not been run.

## Question

In elastic cuckoo hashing (Skarlatos et al., ASPLOS 2020, Section 4), does the paper's adaptive rehash rule reduce insertion failures against the fixed one-step rate in the released C code?

## Hypothesis

With 2 ways, rt 0.6, k 4 and a 32-attempt cap, the adaptive rule cuts total insertion failures per trial by at least 50% against the fixed rule, because the fixed rule lets the old table's live region fill above rt during the resize. Development trials (seeds 0 to 4) already showed the direction, so this run confirms it on unexposed seeds and fixes the size of the effect.

## Data

Seeded pseudo-random 64-bit keys (Python `random.Random(seed)`), BLAKE2b keyed per way. No external data.

## Evaluation cohort

Seeds 1000 to 1004, one trial per seed per arm, both arms on the same seed (same key stream and hash keys). Development slice used before the seal: seeds 0 to 4 (results/exposure-ledger.md). Cohort size 5 is the smallest that clears the precision floor (Analysis plan).

## Methods

src/ecuckoo.py, `fill_elastic(d=2, size=4096 per way, rt=0.6, k=4, max_attempts=32, occ_max=1.65, bin_width=0.05)`: 13516 inserts per trial, one resize from 8192 to 32768 slots. Fixed arm: one rehash step per insert (C code `swaps` = 1). Adaptive arm: after that step, further steps while live-region occupancy (old-table elements over unmigrated slots) is above rt, at most 64 per insert. A failed walk drops the homeless element, as the C code does. Runner: scripts/run_extension.py, which checks the seal and refuses to overwrite results/extension/.

## Control

The fixed one-step rate, which is the released reference implementation's behaviour, on the same seeds, inserts, table size and attempt cap. It is the strongest equally informed control available here: the paper reports no other rehash schedule.

## Primary endpoint

Total failures per trial (insert failures plus rehash failures), fixed minus adaptive, as a fraction of the fixed arm's mean. Target: reduction of at least 0.50.

## Analysis plan

- Independent unit: the seed (one paired trial). No clustering beyond the pairing.
- Estimate: mean paired difference with a 95% t interval (4 degrees of freedom, t = 2.776), divided by the fixed arm mean.
- Precision floor: interval half-width at most 10% of the fixed arm mean. Development values: fixed mean 434.8 failures, paired differences 369, 386, 375, 368, 312 (sd 28.9); half-width at n = 5 is 2.776 x 28.9 / 2.236 = 35.8, under 43.5; at n = 4 it would be 3.182 x 28.9 / 2 = 45.9, over the floor. Minimum detectable effect at n = 5: a difference of about 36 failures, about 8% of the fixed mean.
- Discordant-pair floor: at least 4 of 5 pairs must favour the same arm for a directional call.
- Supported: interval lower bound of the reduction at or above 0.50. Tie: interval inside plus or minus 0.20 (equivalence margin). Refuted: reduction below 0. Anything else: inconclusive.
- Seeds fixed above; no other randomness.

## Secondary measures

- Mechanism check: share of the fixed arm's failures that fall inside the resize window (`resizing_failures` over `failures`); predicted above 0.5 (development: 320 of 379 to 394 of 450).
- Resize length in inserts per arm (development: 8192 fixed, 127 to 200 adaptive).
- Rehash attempts and insert attempts per trial, as the cost of the adaptive rule.

## Costs

Under a minute of CPU for 10 trials, standard library only, through `prt heavy`. No downloads.

## Rerun tolerance

The code is deterministic given the seed: a clean rerun must reproduce every count in rows.jsonl exactly. Any difference is a bug, not noise.

## Failure handling

If the runner exits non-zero or the seal check fails, the attempt and its log are kept, the cause goes in AMENDMENT-1.md, and a new run directory is used. Results are not edited. If the endpoint is inconclusive it is reported as inconclusive; the cohort is not enlarged after seeing results.

## Validation scope

A separate check should recount failures from the same seeds with an independent implementation of the walk before any claim is made; not written in this stage. The result covers 2-ary tables at 4096 slots per way, rt 0.6, k 4, 32 attempts; it says nothing about 3-ary tables (2 or 3 failures per 5 development trials, too few to compare), other attempt caps, or hardware page walks.

## Unrun

- The sealed extension: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./scripts/run_extension.py`
- Separate validator: not written.
- 64-attempt and larger-table checks of the Figure 4 failure onset: not run.
