# tests

`test_ecuckoo.py`: 5 pytest tests. Regular inserts keep every key below the threshold; an elastic resize keeps every key and grows the table; the adaptive rule finishes a resize sooner than the fixed rule; the extension runner refuses to start without a valid seal; and it refuses to overwrite results. Run with `environment/.venv/bin/pytest -q tests` after `uv sync` in environment/.
