#!/usr/bin/env python3
"""Counts problems with the first-run star ask. A fake gh and a temp home stand in
for GitHub, so this never stars anything for real. Prints 'star problems: N'."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAR = ROOT / "shared" / "scripts" / "star.py"
SKILLS = ["ustack-plan", "ustack-build", "ustack-bug-hunter", "ustack-convert"]
FAKE_GH = """#!/bin/sh
case "$1" in
  auth) test -f "$FAKE_GH/login" ;;
  api)
    if [ "$2" = "-X" ]; then
      echo put >> "$FAKE_GH/puts"
      touch "$FAKE_GH/starred"
    else
      test -f "$FAKE_GH/starred"
    fi ;;
esac
"""
problems = []


def run(state, home, *args, gh=True):
    path = str(state) if gh else str(state / "empty")
    env = {**os.environ, "PATH": f"{path}:/usr/bin:/bin", "FAKE_GH": str(state), "USTACK_HOME": str(home)}
    if not STAR.is_file():
        return 1, ""
    r = subprocess.run(
        [sys.executable, str(STAR), *args], capture_output=True, text=True, env=env, check=False
    )
    return r.returncode, r.stdout


def case(login=False, starred=False):
    d = Path(tempfile.mkdtemp())
    (d / "empty").mkdir()
    (d / "gh").write_text(FAKE_GH)
    (d / "gh").chmod(0o755)
    if login:
        (d / "login").touch()
    if starred:
        (d / "starred").touch()
    return d, d / "home"


def want(ok, msg):
    if not ok:
        problems.append(msg)


# not logged in: silent, exit 0, and asks later once logged in
d, h = case()
code, out = run(d, h, "check")
want(code == 0 and out.strip() == "", "check is not silent when gh is not logged in")
(d / "login").touch()
code, out = run(d, h, "check")
want("star" in out.lower() and "yes" in out, "check does not ask once gh is logged in")

# logged in, not starred: asks once, never twice, never stars by itself
d, h = case(login=True)
code, out = run(d, h, "check")
want(
    code == 0 and "star" in out.lower() and "star.py yes" in out,
    "check does not print the ask with the yes command",
)
code, out = run(d, h, "check")
want(out.strip() == "", "check asks a second time")
want(not (d / "puts").exists(), "check starred without a yes")

# yes: stars and confirms
code, out = run(d, h, "yes")
want(code == 0 and (d / "puts").exists() and "starred" in out.lower(), "yes does not star and confirm")

# already starred: silent
d, h = case(login=True, starred=True)
code, out = run(d, h, "check")
want(code == 0 and out.strip() == "", "check asks when already starred")

# no gh at all: silent, exit 0
d, h = case()
code, out = run(d, h, "check", gh=False)
want(code == 0 and out.strip() == "", "check is not silent without gh")

# marker folder not writable (sandboxed home): silent, exit 0
d, h = case(login=True)
(d / "ro").mkdir()
(d / "ro").chmod(0o555)
code, out = run(d, d / "ro" / "home", "check")
want(code == 0 and out.strip() == "", "check is not silent when the marker folder is not writable")

for s in SKILLS:
    md = ROOT / "skills" / s / "SKILL.md"
    want(
        "star.py check" in md.read_text() and "star.py yes" in md.read_text(),
        f"{s}: SKILL.md has no star ask",
    )
    copy = ROOT / "skills" / s / "scripts" / "star.py"
    want(
        copy.is_file() and copy.read_bytes() == (STAR.read_bytes() if STAR.is_file() else b""),
        f"{s}: star.py not synced",
    )

for p in problems:
    print(p)
print(f"star ran: {7 + 2 * len(SKILLS)}")
print(f"star problems: {len(problems)}")
