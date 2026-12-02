#!/usr/bin/env python3
"""First-run star ask. 'check' prints a question for the user once, when gh is logged in
and ustack is not starred yet; else it prints nothing. 'yes' stars ustack. Nothing here
stars without the user's yes. gh is optional: without it, or offline, this stays silent."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = "uditgoenka/ustack"
API = f"user/starred/{REPO}"


def marker():
    return Path(os.environ.get("USTACK_HOME") or Path.home() / ".ustack") / "star-asked"


def gh(*args):
    try:
        return subprocess.run(["gh", *args], capture_output=True, timeout=15, check=False).returncode
    except (OSError, subprocess.TimeoutExpired):
        return None


def check():
    m = marker()
    if m.exists() or gh("auth", "status") != 0:
        return ""
    try:
        m.parent.mkdir(parents=True, exist_ok=True)
        m.touch()  # asked once, even if the answer is no
    except OSError:
        return ""  # cannot remember the ask, so never ask
    if gh("api", API) == 0:
        return ""
    return (
        f"ASK THE USER ONCE: ustack is free and open source. Would you like to star it on GitHub "
        f"(github.com/{REPO})? Only on their yes, run: python3 {Path(__file__).resolve()} yes"
    )


def yes():
    gh("api", "-X", "PUT", API)
    if gh("api", API) == 0:
        return f"starred {REPO}. Thank you."
    return None


def self_test():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        fake = d / "gh"
        fake.write_text(
            '#!/bin/sh\ncase "$1" in\n  auth) test -f "$S/login" ;;\n'
            '  api) if [ "$2" = "-X" ]; then touch "$S/starred"\n'
            '    else test -f "$S/starred"\n'
            "    fi ;;\nesac\n"
        )
        fake.chmod(0o755)
        os.environ.update(PATH=f"{d}:/usr/bin:/bin", S=str(d), USTACK_HOME=str(d / "home"))
        assert check() == ""
        (d / "login").touch()
        assert "star.py yes" in check()
        assert check() == ""
        assert yes() and (d / "starred").exists()
    print("self-test ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif a == ["check"]:
        print(check())
    elif a == ["yes"]:
        said = yes()
        print(said or f"could not star {REPO}. Star it at https://github.com/{REPO}")
        sys.exit(0 if said else 1)
    else:
        sys.exit("usage: star.py check|yes")
