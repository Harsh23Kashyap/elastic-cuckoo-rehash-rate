# Findings: adaptive versus fixed rehash rate in 2-ary elastic cuckoo hashing

Paper: Skarlatos, Kokolis, Xu, Torrellas, Elastic Cuckoo Page Tables, ASPLOS 2020. Code: the authors' MIT-licensed release at commit 1c9680c, reimplemented in Python (src/ecuckoo.py) because the C code uses x86 rdrand.

## Primary result

On 5 of 5 sealed evaluation seeds (1000 to 1004), the adaptive rehash rule from the paper's Section 4 text cut total insertion failures per trial by 0.848 against the fixed one-step rule in the released C code (95% t interval 0.777 to 0.918, n = 5 paired trials). Setting: 2 ways, 4096 slots per way, rt 0.6, k 4, 32-attempt cap, 13516 inserts per trial.

- Adaptive arm: 62, 67, 45, 55 and 76 failures per trial, mean 61.0 (305 failures over 5 trials).
- Control, fixed one-step rate: 415, 413, 407, 386 and 380 failures per trial, mean 400.2 (2001 failures over 5 trials).
- Paired differences: 353, 346, 362, 331, 304. All 5 of 5 pairs favour the adaptive rule.
- Interval half-width 28.2 failures, under the 40.0 precision floor (10% of the fixed mean). The lower bound 0.777 clears the sealed 0.50 target, so the verdict as the protocol defines it is supported.

## Mechanism and cost

- 1742 of the fixed arm's 2001 failures (0.871) fall inside the resize window; the protocol predicted a share above 0.5.
- The resize lasts 8192 inserts under the fixed rule and 131 to 228 inserts under the adaptive rule.
- The adaptive rule used fewer rehash attempts per trial (9818 to 10240 against 27061 to 29261) and fewer insert attempts (24351 to 25990 against 50073 to 52012).

## Checks

- A separate validator (validate/validate_extension.py, no producer imports) recomputed the interval, the verdict and every per-seed count: 31 of 31 checks pass, and 12 of 12 planted corruptions were rejected.
- A clean rerun in the locked environment matched 828 of 828 compared fields exactly (timings excluded), covering both extension arms and the baseline.

## Baseline: what reproduced and what did not

Run on development seeds 0 to 4 (5 trials per setting).

- Reproduced: the Figure 4 ordering (2-ary above 3-ary in attempts and failures at every bin from 0.55 to 0.9) and the Figure 13 peaks at k 4 (Elastic Total 5.95, Insert 3.58, Rehash 2.41, against plot readings of about 5.8, 3.6 and 2.2).
- Did not reproduce at the stated k 4: the drop to 1 attempt after the resize. Our mean over bins 1.65 to 1.95 is 2.03. It does reproduce at k 256 (1.007), the value the C code uses under BLAKE2 hashing.
- Did not reproduce: failure onset. With a 32-attempt cap, 3-ary failures start at occupancy 0.65 (fraction 0.001) and 4-ary at 0.75, where the text says 0.8. The 3-ary elastic table had 3 failures over 5 trials of 24576 inserts at k 4 (2 at k 256), where the text reports none.
- Possible setup differences, not tested: the C code caps a walk at 64 attempts, not 32, and our tables have 4096 slots per way.

## Limits

- One configuration: 2-ary, 4096 slots per way, rt 0.6, k 4, 32 attempts. Nothing here covers 3-ary tables, other attempt caps, other table sizes or hardware page walks.
- Software only: failure counts in a Python model, not page-walk latency or MMU cost.
- The validator recomputes from the recorded rows; no independent reimplementation of the insertion walk was written.
- The adaptive rule follows our reading of the Section 4 text, with a cap of 64 extra steps per insert that we chose.
- Development seeds already showed the direction before the seal; the evaluation seeds fixed the size of the effect.

## Unrun

- 64-attempt and larger-table checks of the failure onset: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./scripts/run_baseline.py` after changing its fixed constants ATTEMPTS (32 to 64) and SIZE (4096 upward); not run.
- An independent reimplementation of the insertion walk for validation: not written.
- 3-ary comparison of the two rehash rules: not run (2 or 3 failures per 5 development trials, too few to compare).
