# Feasibility

- Hardware: Apple Silicon laptop, CPU only.
- Python 3.13.14 (uv-managed, environment/.venv), uv 0.11.31. System python3 is 3.14.6 and also runs the code (standard library only).
- Install commands actually used: `cd environment && uv lock && uv sync --python python3`. Lockfile: environment/uv.lock (pytest 8.3.4, pluggy 1.7.0, packaging 26.4 and their resolved set).
- Runtime dependencies: none outside the standard library (hashlib.blake2b, random, json).
- Pinned inputs: paper PDF sha256 b42daec369f1ccdc16b9861bf0039df1e1670455155429e7d0c2ab255b10098b; reference C code commit 1c9680c30fa2960bf38d55c6ba9e6e7128726885 (read only, not built: it uses x86 `_rdrand` intrinsics and `-mrdrnd`).
- Preflight: `environment/.venv/bin/pytest -q tests` passed 5 of 5. Baseline dev-001 ran in 13.76 s for 4 regular and 2 elastic settings over 5 trials. The 10 development trials of the extension design were not timed.
- Data: none downloaded; keys are seeded pseudo-random 64-bit integers.
