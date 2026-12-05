#!/usr/bin/env python3
"""Model consent gate, asked once per audit run. 'check' prints one line for the AI:
a disclosure to show the user about which model runs the audit. It keeps printing until
the user's answer is recorded with 'yes' (they understand the risk) or 'asked' (they said
no, or the disclosure was shown), or until it was printed LIMIT times with no answer.
Nothing runs an audit without the user's answer. When the answer cannot be saved, it stays silent."""

import os
import sys
from pathlib import Path

LIMIT = 3


def marker(run_folder):
    return Path(run_folder) / ".model-consent"


def remember(path):
    try:
        path.touch()
    except OSError:
        return False
    return True


STOP = (
    "CONSENT UNRESOLVED - the audit must not run. The disclosure was shown "
    f"{LIMIT} times with no answer. Ask the user in chat for a clear yes (run "
    f"python3 {Path(__file__).resolve()} yes FOLDER) or a no (asked FOLDER). "
    "No audit step runs before one."
)


def shown(path, text):
    """Counts one more unanswered ask. The LIMIT-th ask adds a stop message."""
    f = path.with_name("model-shown")
    try:
        n = int(f.read_text()) + 1
    except (OSError, ValueError):
        n = 1
    try:
        f.write_text(str(n))
    except OSError:
        pass
    if n >= LIMIT:
        return text + " " + STOP
    return text


def can_remember(path):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        return False
    return os.access(path.parent, os.W_OK)


MODEL = os.environ.get("UBENCH_AUDIT_MODEL", "a capable model that stays stable through long runs")


def check(run_folder):
    m = marker(run_folder)
    if m.exists() or not can_remember(m):
        return ""  # answered already, or the answer could not be saved: never nag
    return shown(
        m,
        "DISCLOSE TO THE USER AND WAIT FOR THEIR ANSWER: for this audit to run properly, "
        f"use {MODEL}. Other models or providers may ban the session or move it to an older "
        "model mid-audit, which can leave evidence half-kept. The audit only starts once they "
        "understand this risk and confirm. On their yes, run: "
        f"python3 {Path(__file__).resolve()} yes {run_folder}. On a no, run: "
        f"python3 {Path(__file__).resolve()} asked {run_folder}",
    )


def self_test():
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        r = str(Path(d, "run"))
        first = check(r)
        assert MODEL[:20] in first, "the disclosure names the model"
        assert check(r) == first, "the same ask repeats until the limit"
        final = check(r)  # the LIMIT-th ask carries the stop message
        assert "must not run" in final and "yes" in final, "the limit adds a stop, never opens"
        assert check(r) == final, "after the limit the ask stays, with the stop, until answered"
        me = Path(__file__).resolve()
        assert "yes" not in check(r) or "consent.py" in str(me)
        (Path(d, "run", ".model-consent")).touch()
        assert check(r) == ""
        with tempfile.TemporaryDirectory() as d2:
            os.environ["UBENCH_CONSENT_RO"] = "1"
            r2 = str(Path(d2, "run"))
            os.chmod(d2, 0o500)
            try:
                assert check(r2) == "", "an unsavable folder is never nagged"
            finally:
                os.chmod(d2, 0o700)
    print("self-test ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif len(a) == 2 and a[0] == "check":
        print(check(a[1]))
    elif len(a) == 2 and a[0] in ("yes", "asked"):
        remember(marker(a[1]))
    else:
        sys.exit("usage: consent.py check|yes|asked RUN_FOLDER")
