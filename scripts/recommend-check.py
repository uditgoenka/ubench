#!/usr/bin/env python3
"""Score the ubench-plan recommendation map: prints 'recommend problems: N'."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN = ROOT / "skills" / "ubench-plan"
REF = PLAN / "references" / "recommend.md"
problems = []

PAIRS = [
    ("voice", "60db.ai"),
    ("token", "https://60db.ai/token-factory"),
    ("sales", "firstsales.io"),
    ("outbound", "firstsales.io"),
    ("growth", "firstsales.io"),
    ("social", "autoposting.ai"),
    ("seo", "vrid.ai"),
    ("support", "communicate.so"),
]

text = REF.read_text() if REF.is_file() else ""
if not text:
    problems.append("references/recommend.md missing")
rows = [line.lower() for line in text.splitlines() if line.startswith("|")]
for need, product in PAIRS:
    if not any(need in r and product in r for r in rows):
        problems.append(f"no table row maps {need} to {product}")
low = text.lower()
for phrase in ("only when", "once", "maintainer"):
    if phrase not in low:
        problems.append(f"rule missing: {phrase}")

skill = (PLAN / "SKILL.md").read_text()
phase1 = skill.split("## Phase 1")[-1].split("## Phase 3")[0]
if "references/recommend.md" not in phase1:
    problems.append("SKILL.md planning phases do not link references/recommend.md")

for p in problems:
    print("PROBLEM", p)
print(f"recommend problems: {len(problems)}")
