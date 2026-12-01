# Adaptive rehash rate in elastic cuckoo hashing

A software study of the elastic cuckoo hashing scheme in Skarlatos, Kokolis, Xu and Torrellas, "Elastic Cuckoo Page Tables" (ASPLOS 2020). It reproduces two of the paper's figures in a Python model and then tests one question the paper text and the released code answer differently.

## Question

During a gradual resize, how fast should the table move old entries into the new table? The paper's Section 4 text describes an adaptive rate; the released C code (MIT, commit 1c9680c) rehashes a fixed one entry per insert. We asked whether the adaptive rule reduces insertion failures in a 2-ary elastic table.

## Finding

On 5 of 5 sealed evaluation seeds (1000 to 1004), the adaptive rule cut insertion failures per trial by 0.848 against the fixed one-step control (95% t interval 0.777 to 0.918, n = 5 paired trials). Setting: 2 ways, 4096 slots per way, rt 0.6, k 4, 32-attempt cap, 13516 inserts per trial.

- Adaptive: mean 61.0 failures per trial (305 over 5 trials).
- Control, fixed one-step rate: mean 400.2 failures per trial (2001 over 5 trials).
- 1742 of the control's 2001 failures (0.871) fall inside the resize window, which lasts 8192 inserts under the fixed rule and 131 to 228 under the adaptive rule.
- Limit: one configuration in a software model. Nothing here measures page-walk latency, 3-ary tables, other attempt caps or other table sizes.

Full numbers are in FINDINGS.md; every number on the site traces to a claim in CLAIMS.md and claims.json.

## What was reproduced, extended and measured

- Reproduced (development seeds 0 to 4): the Figure 4 ordering of 2-ary above 3-ary, and the Figure 13 peaks at k 4 (Total 5.95, Insert 3.58, Rehash 2.41 against plot readings of about 5.8, 3.6 and 2.2).
- Did not reproduce: the drop to 1 attempt after the resize at k 4 (we get 2.03; at k 256, the value the C code uses, we get 1.007); 3-ary failure onset at 0.8 (we see 0.65); no failures in 3-ary elastic tables (we see 3 in 5 trials). Possible setup differences, not tested: the C code caps a walk at 64 attempts, not 32, and our tables have 4096 slots per way.
- Extended and measured: the adaptive versus fixed rehash rule above, run once under a sealed protocol (PROTOCOL.md, results/freeze.json).
- The site (website/) shows the paper result and our result side by side, a seed bench for the 5 evaluation seeds, and a JSON export of any seed comparison.

## Install and run

Python 3.12 or later; the code uses only the standard library.

```
cd environment && uv sync && cd ..
environment/.venv/bin/pytest -q tests
python3 scripts/run_baseline.py --run dev-002
python3 validate/validate_extension.py     # writes results/extension-validation.json; refuses to overwrite
python3 validate/compare_rerun.py          # writes results/rerun.json; refuses to overwrite
```

`scripts/run_extension.py` refuses to start unless results/freeze.json matches the sealed files, and refuses to write over results/extension/. To re-check saved outputs without overwriting them, copy validate/ and results/ to a scratch folder first (codex-tasks.json shows how).

Site:

```
cd website
npm ci
npm run build      # writes website/dist/
npm run check      # projection check against results and claims
npm run preview    # serves on 127.0.0.1
```

## Evidence labels

- clean rerun: extension and baseline numbers (828 of 828 compared fields matched in a rerun).
- separately implemented local validation: the interval, verdict and per-seed counts (31 of 31 checks pass; 12 of 12 planted corruptions rejected).
- locally frozen: the protocol and evaluation seeds.
- locally QA checked: the site (39 of 39 checks).
- unrun: the 64-attempt and larger-table onset checks, an independent reimplementation of the insertion walk, and a 3-ary comparison of the two rules.
- awaiting deployment: the hosted site.

## Licenses and credits

Our code is MIT (LICENSE). The mechanism reimplements the authors' MIT-licensed C release; see THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md. No C source is copied here.

## Assistance and affiliation

This study was done with help from AI coding tools; every number was produced by the scripts here and checked by the validator. It is an independent project and is not affiliated with or endorsed by the paper's authors or their institutions.
