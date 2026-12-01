"""Run the sealed extension runner once and keep a gzip receipt of the call.

Usage: python3 scripts/run_with_receipt.py <receipt name>
The receipt goes to results/receipts/<name>.json.gz and is never overwritten.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

name = sys.argv[1]
os.makedirs(os.path.join(PKG, "results", "receipts"), exist_ok=True)
runner = os.path.join(HERE, "run_extension.py")
inputs = [os.path.join(PKG, p) for p in ("PROTOCOL.md", "scripts/run_extension.py", "src/ecuckoo.py")]
rec = integrity.run_with_receipt([sys.executable, runner], os.path.join(PKG, "results", "receipts", name + ".json.gz"),
                                 cwd=PKG, timeout=1800, inputs=inputs)
print(f"returncode={rec['returncode']} seconds={rec['seconds']} timed_out={rec['timed_out']}")
sys.stdout.write(rec["stdout"])
sys.stderr.write(rec["stderr"])
sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)
