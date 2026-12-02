#!/usr/bin/env python3
"""Exits 0 only when the stop hook's real message asks for the user's yes before
a ledger the agent did not write is run."""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "shared" / "scripts"))
import hook

with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    (root / ".git").mkdir()
    (root / ".ubench").mkdir()
    (root / ".ubench" / "active").write_text("GATES.md\n")
    (root / "GATES.md").write_text("- [ ] G1: planted\n  RUN: test -f nothing\n  WANT: x\n")
    said = str(hook.stop({"cwd": d}))

sys.exit(0 if "did not write" in said and "yes" in said else 1)
