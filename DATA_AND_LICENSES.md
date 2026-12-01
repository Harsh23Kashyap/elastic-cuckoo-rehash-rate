# Data and licenses

| Item | Source | License | Where it lives |
|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/src, website/build, website/tools) | written for this study | MIT (LICENSE) | public |
| Insertion and resize mechanism | reimplemented from the authors' Elastic Cuckoo Hashing C release, commit 1c9680c | MIT, Copyright (c) 2020 Dimitrios Skarlatos | reimplemented in src/ecuckoo.py; the C copy stays private |
| Paper | Skarlatos, Kokolis, Xu, Torrellas, Elastic Cuckoo Page Tables, ASPLOS 2020 (see SOURCES.md) | publisher terms | private copy only; not redistributed |
| Inputs | none downloaded: keys are generated from seeds 0 to 4 (development) and 1000 to 1004 (evaluation) | not applicable | generated at run time |
| Results (results/) | produced by the scripts here | MIT with the code | public |
| pytest 8.3.4 | PyPI, pinned in environment/uv.lock | MIT | installed into environment/.venv, not shipped |
| Vite, TypeScript | npm, dev dependencies | MIT, Apache-2.0 | not shipped in website/dist |
| Unslop signs list | heydamir/unslop, commit 620163e | CC BY 4.0 | used for the design review only; no text reproduced |

No personal data and no dataset larger than 100 MB is involved.
