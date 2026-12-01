# Gap

## Demonstrated

Skarlatos et al. (ASPLOS 2020) show, with random 64-bit keys hashed by BLAKE, that regular 2-ary cuckoo hashing degrades after occupancy 0.5 and 3, 4 and 8-ary after about 0.7 (Figure 4), and that 3-ary elastic cuckoo hashing with rehashing threshold 0.6 and multiplicative factor 4 keeps average insertion attempts under 6 with no insertion failure while the table grows to twice its original capacity (Figure 13). The system results (41% lower address translation overhead, 3 to 18% speedup) come from full-system simulation of 11 workloads and are not in scope here.

## Reproducible here

Figures 4 and 13 only: they need random keys and a hash function, and the paper states only occupancy matters. Both were rerun on 5 development trials with a Python reimplementation (see BASELINE_FIDELITY.md). The page-walk and speedup numbers need a simulator and are not reproducible on this laptop.

## Weakness

- Section 4 says that when the live region of the old table is fuller than the fraction that triggered the resize, several elements are rehashed per insert. The released C code rehashes a fixed number (`swaps`) per insert and has no such rule, and the paper's Figure 13 setting does not say which was used. With the fixed rule, our 2-ary runs at rt 0.6 had 320 to 394 failures inside the resize window per trial (5 development trials).
- The stated k = 4 does not reproduce the Figure 13 tail of 1 attempt; k = 256, which the C code forces under blake2, does.
- The text gives no trials per point and says failure is after 32 attempts while the code uses 64.

## Prior work

Not searched (quick depth). In the paper itself, Section 8.3.4 reports that 2-ary cuckoo page tables need 63.3% (4KB) and 84% (THP) more rehashes than 3-ary, which motivates the 3-ary choice but does not separate the rehash rule from the number of ways. The later MICRO 2025 LVM paper from the same group compares against elastic cuckoo page tables; it was screened, not read for this question.

## Outcomes

- Useful: the adaptive rule cuts total insertion failures per trial by at least 50% against the fixed rule at equal inserts, with the paired 95% interval above 50%.
- Tie: the reduction is within plus or minus 20%; then failures come from the random walk at occupancy rt itself, not from live-region growth.
- Failure of the idea: the adaptive rule increases failures, or the interval spans both 20% and 50% (inconclusive).
