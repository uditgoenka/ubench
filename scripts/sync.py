#!/usr/bin/env python3
"""Copy shared scripts and references into every skill, so each skill installs alone."""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for skill in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
    for kind in ("scripts", "references"):
        (skill / kind).mkdir(exist_ok=True)
        for src in sorted((ROOT / "shared" / kind).iterdir()):
            if src.is_file():
                shutil.copy2(src, skill / kind / src.name)
    print(f"synced {skill.name}")

PARTIAL = {
    "safety.md": ["ubench-build", "ubench-bug-hunter", "ubench-security-audit"],
    "ui-audit.md": ["ubench-build", "ubench-bug-hunter"],
}  # shared by some skills, not all
for name, skills in PARTIAL.items():
    for skill in skills:
        shutil.copy2(ROOT / "shared" / "partial" / name, ROOT / "skills" / skill / "references" / name)
