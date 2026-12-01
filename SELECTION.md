# Paper selection


Candidates examined: 3 of a possible 4. The first two failed the gate, so a third was examined and passed.

## Candidate 1: Agentic Architect: An Agentic AI Framework for Architecture Design Exploration and Optimization

- Venue and year: arXiv preprint 2604.25083, April 2026
- Authors: Vasilis Kypriotis, Alexander Blasberg, Alexandros Moiras, Dimitrios Skarlatos (arXiv metadata; Skarlatos last of 4, CMU). The homepage lists 3 authors.
- Open access: https://arxiv.org/abs/2604.25083
- Code: none linked on the arXiv page or the homepage. Data: 213 and 191 simulator traces; not checked for release.
- Gate: authorship pass; access pass; artifact fail (no code); compute fail (LLM-driven code evolution plus cycle-accurate simulation of each candidate design; needs a simulator build and an LLM); scale fail (the result is IPC speedup from simulation).
- Result: fails the gate. Substance not scored.

## Candidate 2: Learning to Walk: Architecting Learned Virtual Memory Translation (LVM)

- Venue and year: MICRO 2025, DOI 10.1145/3725843.3756093
- Authors: Kaiyang Zhao, Yuang Chen, Xenia Xu (CMU), Dan Schatzberg (Meta), Nastaran Hajinazar, Rupin Vakharwala, Andy Anderson (Intel), Dimitrios Skarlatos (CMU, last of 8). Taken from the PDF title block.
- Open access: https://www.cs.cmu.edu/~dskarlat/publications/lvm_micro25.pdf (paper licensed CC BY 4.0, per its first page)
- Code: none found. The PDF cites no repository of its own; the CMU-CAOS GitHub organisation (19 repositories listed) has no LVM repository. The paper says the implementation is 4200 lines of C and C++.
- Data: virtual address spaces of GraphBIG, key-value, bioinformatics, database and HPC workloads plus four Meta production workloads. No released traces found.
- Gate: authorship pass; access pass; artifact fail; data fail (no public address-space traces; the Meta workloads are private); compute fail for the headline result (SST full-system simulation).
- Result: fails the gate. Substance not scored.

## Candidate 3: Elastic Cuckoo Page Tables: Rethinking Virtual Memory Translation for Parallelism (chosen)

- Venue and year: ASPLOS 2020, DOI 10.1145/3373376.3378493
- Authors: Dimitrios Skarlatos, Apostolos Kokolis, Tianyin Xu, Josep Torrellas, all University of Illinois at Urbana-Champaign at the time (PDF title block). Skarlatos is first of 4; this was his PhD work before joining CMU.
- Open access: https://www.cs.cmu.edu/~dskarlat/publications/cuckoo_asplos20.pdf (author copy, ACM copyright notice; 16 pages)
- Code: https://github.com/dskarlatos/ElasticCuckooHashing at commit 1c9680c30fa2960bf38d55c6ba9e6e7128726885, MIT License (LICENSE file read: "Copyright (c) 2020 Dimitrios Skarlatos"). About 2100 lines of C. It bundles BLAKE2 and CityHash reference code. The README calls it a reference implementation "not optimized for performance". It calls x86 `_rdrand` intrinsics and builds with `-mrdrnd`, so it will not compile as written on an Apple Silicon laptop. It has no script that regenerates the paper's figures.
- Data: none needed. Figures 4 and 13 use random 64-bit keys hashed with BLAKE; the paper states "The actual size of the cuckoo hash table does not matter, but only the hash table occupancy."
- Result to reproduce: Figure 13 (Section 8.1), average insertion attempts and insertion failure probability after 32 attempts as a function of occupancy, for 3-ary regular cuckoo hashing and 3-ary elastic cuckoo hashing with rehashing threshold 0.6 and multiplicative factor 4. Figure 4 (Section 2.3), the same curves for 2, 3, 4 and 8-ary regular cuckoo hashing, is the baseline.
- Gate:
  - authorship: pass (first author)
  - access: pass (author PDF on the official homepage)
  - artifact: pass with a caveat. The released code is MIT licensed but is C with x86-only intrinsics and no figure script. The plan is a small Python reimplementation (standard library `hashlib.blake2b`, plus numpy if needed), with the C code as the reference for the algorithm.
  - data: pass (synthetic random keys, as in the paper)
  - compute fit: pass. Counting insertion attempts for tables of about 10^4 to 10^5 slots per run is a CPU job of minutes, not hours (estimate, unrun).
  - scale: pass. The paper says only occupancy matters, so a small table should still show the effect.
  - result type: a count (insertion attempts, failure probability), not wall-clock.
- Substance scores:
  - scientific value: 20 of 30. Elastic cuckoo hashing is the core idea of a best-paper page-table design.
  - centrality: 22 of 25. First-author work; the hashing algorithm is the paper's main contribution.
  - headroom: 12 of 20. The paper gives one parameter setting (3-ary, threshold 0.6, k = 4, 32 attempts). Other ways, thresholds, k values and key distributions are open to test.
  - scale invariance: 14 of 15. The paper states the curves depend on occupancy, not size.
  - application and fit: 6 of 10. Directly relevant to his page-table line of work; the later MICRO 2025 LVM paper compares against elastic cuckoo page tables, so a result here connects to his current work.
  - total: 74 of 100.

## Chosen paper

Chosen paper: Elastic Cuckoo Page Tables: Rethinking Virtual Memory Translation for Parallelism (ASPLOS 2020). It is the first candidate that passes the gate. Candidates 1 and 2 have no released code or public data and need simulators. Reproducing Figure 13 needs only random keys and a hash function, and its result is a count that the paper says does not depend on table size.

Limits of this choice: the paper is from 2020 and from his PhD, not his CMU group. The released code has no figure script. The Figure 13 numbers are read off a plot, so the reproduction tolerance has to allow for reading error.
