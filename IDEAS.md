# Ideas

## Candidates

1. Adaptive rehash rule (Section 4 text) versus fixed one-step rehash (C code), 2-ary elastic, rt 0.6, k 4: failures per trial. Chosen.
2. 2-ary elastic at rt 0.6 versus rt 0.4, k 4: does rt below the 2-ary failure onset remove failures? The development check already shows 45.4 versus 3.9 failures per 1000 resizing inserts (5 trials each), so little is left to learn.
3. Multiplicative factor k = 4 versus k = 256 on the post-resize attempt count: already settled by the baseline (2.03 versus 1.007 in bins 1.65 to 1.95), so it is a reproduction note, not an extension.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: the source paper itself, Skarlatos et al., ASPLOS 2020 (https://www.cs.cmu.edu/~dskarlat/publications/cuckoo_asplos20.pdf), which states the adaptive rule in Section 4 but reports Figure 13 for 3-ary only and does not compare the rule against fixed-rate rehashing.

## Chosen hypothesis

Mechanism: with one rehash step per insert, new inserts that land in the old table's live region arrive faster than the shrinking live region loses elements, so live-region occupancy rises during the resize and random walks there fail. The adaptive rule rehashes until live occupancy is back at rt, which ends the resize early and moves most inserts into the larger new table.

Prediction for 2-ary, rt 0.6, k 4, 32 attempts, 4096 slots per way, 13516 inserts per trial: total failures per trial fall by at least 50% under the adaptive rule. The fixed arm should have most of its failures inside the resize window (mechanism check: share above 0.5). A tie (within 20%) would mean the failures come from the walk at occupancy rt, not from the rehash rate. The cost the adaptive rule pays is burst rehash work, recorded as rehash attempts and resize length.
