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
ran = 0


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
    global ran
    ran += 1
    if not ok:
        problems.append(msg)


# not logged in: shows the star link, no star command, and keeps showing it until marked
d, h = case()
code, out = run(d, h, "check")
want(
    code == 0
    and "github.com/uditgoenka/ustack" in out
    and "star.py asked" in out
    and "star.py yes" not in out,
    "check does not show the link when gh is not logged in",
)
want(not (h / "star-asked").exists(), "check marked asked before the link was shown")
code, out = run(d, h, "check")
want("star.py asked" in out, "check stops showing the link before it is marked")
code, out = run(d, h, "asked")
code, out = run(d, h, "check")
want(code == 0 and out.strip() == "", "check shows the link again after it is marked")

# logged in, not starred: asks with yes and asked, keeps asking until answered, never stars alone
d, h = case(login=True)
code, out = run(d, h, "check")
want(
    code == 0 and "star.py yes" in out and "star.py asked" in out,
    "check does not print the ask with the yes and asked commands",
)
want(not (h / "star-asked").exists(), "check marked asked before the user answered")
code, out = run(d, h, "check")
want("star.py yes" in out, "check stops asking before the user answered")
want(not (d / "puts").exists(), "check starred without a yes")

# no: marked, silent after, nothing starred
code, out = run(d, h, "asked")
code, out = run(d, h, "check")
want(code == 0 and out.strip() == "" and not (d / "puts").exists(), "check asks again after a no")

# yes: stars, confirms, and never asks again
d, h = case(login=True)
code, out = run(d, h, "yes")
want(code == 0 and (d / "puts").exists() and "starred" in out.lower(), "yes does not star and confirm")
code, out = run(d, h, "check")
want(out.strip() == "", "check asks again after a yes")

# already starred: silent
d, h = case(login=True, starred=True)
code, out = run(d, h, "check")
want(code == 0 and out.strip() == "", "check asks when already starred")

# nobody answers: asked or shown at most 3 times, then silent
for login, cmd in ((True, "star.py yes"), (False, "star.py asked")):
    d, h = case(login=login)
    outs = [run(d, h, "check")[1] for _ in range(4)]
    want(
        all(cmd in o for o in outs[:3]) and outs[3].strip() == "",
        f"check is not silent after 3 unanswered asks (logged in: {login})",
    )

# no gh at all: shows the link, exit 0
d, h = case()
code, out = run(d, h, "check", gh=False)
want(code == 0 and "github.com/uditgoenka/ustack" in out, "check does not show the link without gh")

# marker folder not writable (sandboxed home): silent, exit 0
d, h = case(login=True)
(d / "ro").mkdir()
(d / "ro").chmod(0o555)
code, out = run(d, d / "ro" / "home", "check")
want(code == 0 and out.strip() == "", "check is not silent when the marker folder is not writable")

for s in SKILLS:
    md = ROOT / "skills" / s / "SKILL.md"
    want(
        all(f"star.py {c}" in md.read_text() for c in ("check", "yes", "asked")),
        f"{s}: SKILL.md has no star ask",
    )
    copy = ROOT / "skills" / s / "scripts" / "star.py"
    want(
        copy.is_file() and copy.read_bytes() == (STAR.read_bytes() if STAR.is_file() else b""),
        f"{s}: star.py not synced",
    )

for p in problems:
    print(p)
print(f"star ran: {ran}")
print(f"star problems: {len(problems)}")
