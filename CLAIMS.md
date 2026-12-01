# Claims

Every sentence and number for the site and the email. Machine copy with evidence pointers: claims.json.

| ID | Claim | Label | Evidence |
|---|---|---|---|
| C1 | On 5 of 5 sealed evaluation seeds, the adaptive rehash rule from the paper's Section 4 text cut total insertion failures per trial by 0.848 against the fixed one-step rule in the released C code (95% interval 0.777 to 0.918). | clean rerun | results/extension-primary.json (primary.value, primary.ci95); results/extension-validation.json; results/rerun.json |
| C2 | Setting: 2 ways, 4096 slots per way, rt 0.6, k 4, 32-attempt cap, 13516 inserts per trial. | locally frozen | PROTOCOL.md Methods; results/freeze.json |
| C3 | The adaptive arm averaged 61.0 failures per trial and the fixed control 400.2 (305 and 2001 failures over 5 trials). | clean rerun | results/extension-primary.json; results/extension/rows.jsonl |
| C4 | All 5 of 5 paired trials favour the adaptive rule; paired differences were 353, 346, 362, 331 and 304 failures. | clean rerun | results/extension-primary.json (paired_differences) |
| C5 | The interval half-width was 28.2 failures, under the 40.0 precision floor, and the lower bound cleared the sealed 0.50 target. | separately implemented local validation | results/extension-primary.json; results/extension-validation.json |
| C6 | 1742 of the fixed arm's 2001 failures (0.871) fall inside the resize window. | clean rerun | results/extension-primary.json (secondary) |
| C7 | The resize lasts 8192 inserts under the fixed rule and 131 to 228 inserts under the adaptive rule. | clean rerun | results/extension-primary.json (secondary.resize_inserts) |
| C8 | The adaptive rule used fewer rehash attempts per trial (9818 to 10240 against 27061 to 29261) and fewer insert attempts (24351 to 25990 against 50073 to 52012). | clean rerun | results/extension-primary.json (secondary) |
| C9 | A separate validator passed 31 of 31 checks and rejected 12 of 12 planted corruptions. | separately implemented local validation | results/extension-validation.json |
| C10 | A clean rerun matched 828 of 828 compared fields exactly. | clean rerun | results/rerun.json |
| C11 | The Figure 13 peaks reproduce at k 4: Elastic Total 5.95, Insert 3.58, Rehash 2.41, against plot readings of about 5.8, 3.6 and 2.2. | clean rerun | results/baseline/dev-001/baseline.json; BASELINE_FIDELITY.md Verdict |
| C12 | The drop to 1 attempt after the resize does not reproduce at the stated k 4 (mean 2.03 over bins 1.65 to 1.95) but does at k 256 (1.007), the value the C code uses under BLAKE2. | clean rerun | results/baseline/dev-001/baseline.json; BASELINE_FIDELITY.md Verdict |
| C13 | With a 32-attempt cap, 3-ary failures start at occupancy 0.65 where the text says 0.8, and the 3-ary elastic table had 3 failures over 5 trials of 24576 inserts where the text reports none; the C code caps walks at 64 attempts, a setup difference we did not test. | clean rerun | results/baseline/dev-001/baseline.json; BASELINE_FIDELITY.md Verdict |
| C14 | The result covers one configuration in a Python model; it says nothing about 3-ary tables, other attempt caps, other table sizes or hardware page walks. | proposed | PROTOCOL.md Validation scope |
| C15 | Per evaluation seed (1000, 1001, 1002, 1003, 1004): fixed control failures 415, 413, 407, 386, 380, of which 368, 351, 370, 342, 311 fell inside the resize window; adaptive failures 62, 67, 45, 55, 76, of which 15, 5, 8, 10, 7 fell inside its resize window of 144, 141, 150, 131, 228 inserts. | clean rerun | results/extension/rows.jsonl; results/extension-primary.json secondary |

Baseline claims C11 to C13 use development seeds 0 to 4 (5 trials per setting); C1 to C10 and C15 use evaluation seeds 1000 to 1004.
