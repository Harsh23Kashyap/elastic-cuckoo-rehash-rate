# src

`ecuckoo.py`: d-ary cuckoo hashing and elastic cuckoo hashing in Python (standard library only, BLAKE2b from hashlib). It follows Sections 2.3 and 4 of the paper and the authors' MIT-licensed C release at commit 1c9680c. Both rehash rules live here: the fixed one-step rate from the C code and the adaptive rate from the Section 4 text. Differences from the C code are listed in BASELINE_FIDELITY.md.
