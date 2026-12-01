# Substance

## What an expert learns

The released elastic cuckoo code rehashes one slot per insert, which leaves the 2-ary resize open for 8192 inserts and puts 1742 of 2001 failures inside it, while the adaptive rate described in the paper's text closes the resize in 131 to 228 inserts and cuts failures by 0.848 (95% interval 0.777 to 0.918, 5 paired trials).

## Strongest objection

This is a Python model at one configuration (2-ary, 4096 slots per way, 32 attempts, k 4) with an adaptive rule written from our reading of Section 4, including a per-insert step cap we chose; the paper evaluates 3-ary tables, where both rules saw too few failures to compare, and the same baseline missed the paper's failure onset and post-resize tail at k 4, so the absolute failure counts may reflect our setup rather than the authors'.

## Auditor verdict

Accept. All 15 claims in claims.json trace to existing evidence files, and their display values appear on the built site; the primary 0.8476 (95% interval 0.7771 to 0.918, 5 of 5 pairs) is in results/extension-primary.json, recomputed by the separate validator (31 of 31 checks) and matched by the clean rerun (828 of 828 fields). The objection above stands as a scope limit, and the site and email state it, so the package is not thin for a one-configuration software study.
