#!/usr/bin/env python3
"""Hooks. 'stop' blocks the end of a turn while an active run has unmet gates.
'pretool' blocks an edit to a locked check file. Both are silent when no run is active."""

import contextlib
import io
import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gates
import tracker

RELEASE_AFTER = 6


def find_root(cwd):
    p = Path(cwd or os.getcwd()).resolve()
    return next((d for d in [p, *p.parents] if (d / ".ubench").is_dir()), None)


def cards(root):
    out = []
    for f in (root / ".ubench" / "climb").glob("*/card.json"):
        try:
            c = json.loads(f.read_text())
        except ValueError:
            continue
        c["open"] = not (c["best"] <= c["target"] if c["direction"] == "min" else c["best"] >= c["target"])
        out.append(c)
    return out


def bars(root, names):
    """The progress line of each Tasks.md that sits beside an active ledger."""
    out = []
    for name in names:
        tasks = (root / name).parent / "Tasks.md"
        # A tracker that cannot be read costs the bar, never the block.
        with contextlib.suppress(OSError, ValueError), contextlib.redirect_stdout(io.StringIO()) as buf:
            tracker.progress(tasks)
            out.append(buf.getvalue().strip())
    return out


def stop(event):
    root = find_root(event.get("cwd"))
    if not root or not (root / ".ubench" / "active").is_file():
        return None
    unmet = []
    active = list(filter(None, map(str.strip, (root / ".ubench" / "active").read_text().splitlines())))
    for name in active:
        if not (root / name).is_file():
            unmet.append(
                f"{name}: the ledger is missing. Restore it, or "
                f"remove its line from .ubench/active and tell the user"
            )
            continue
        found, drops, errors = gates.parse(root / name)
        unmet += [f"{name}: {e}" for e in errors]
        unmet += [
            f"{name}: {g['id']} {g['title']}" for g in found if not gates.met(g) and g["id"] not in drops
        ]

    memo = root / ".ubench" / "hook-state.json"
    if not unmet:
        memo.unlink(missing_ok=True)
        return None
    old = json.loads(memo.read_text()) if memo.is_file() else {}
    sig = "\n".join(unmet)
    count = old.get("count", 0) + 1 if old.get("sig") == sig else 1
    memo.write_text(json.dumps({"sig": sig, "count": count}))
    if count > RELEASE_AFTER:
        return None
    lines = [f"{len(unmet)} gate(s) unmet. Do the work, then run gates.py run on the ledger:"] + unmet[:12]
    lines += [f"Show the user this line: {b}" for b in bars(root, active)]
    lines.append("A ledger you did not write this session: show the user its RUN lines and get a yes first.")
    lines += [
        f"Climb '{c['name']}' lost {c['losses']} tries in a row: run the 25-option pass first."
        for c in cards(root)
        if c["open"] and c.get("losses", 0) >= 3
    ]
    lines.append("If a gate is impossible, add 'DROP: <id> <reason>' and tell the user. Do not delete it.")
    return {"decision": "block", "reason": "\n".join(lines)}


def targets(event):
    ti = event.get("tool_input") or {}
    out = [ti[k] for k in ("file_path", "notebook_path") if isinstance(ti.get(k), str)]
    for v in ti.values():
        if isinstance(v, str):
            out += re.findall(r"^\*\*\* (?:Update|Delete|Add) File: (.+)$", v, re.MULTILINE)
    return out


def lock_hit(root, t):
    """The (lock file, climb name) that holds path t, or None."""
    for c in cards(root):
        if not c["open"]:
            continue

        for lock in c["lock"]:
            held = (root / lock).resolve()
            if t == held or held in t.parents:
                return lock, c["name"]
    return None


def pretool(event):
    root = find_root(event.get("cwd"))
    if not root:
        return None
    for t in targets(event):
        t = (root / t).resolve() if not os.path.isabs(t) else Path(t).resolve()
        hit = lock_hit(root, t)
        if hit:
            return (
                f"{hit[0]} is the locked check of climb '{hit[1]}'. Fix the code, not the check. "
                f'If the check is wrong, edit it and run: climb.py relock {hit[1]} --why "<reason>".'
            )
    return None


def self_test():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d).resolve()
        (root / ".ubench" / "climb" / "c").mkdir(parents=True)
        ledger = root / "GATES.md"
        ledger.write_text("- [ ] G1: works\n  RUN: echo ok && test -d .\n  WANT: ^ok$\n")
        (root / ".ubench" / "active").write_text("GATES.md\n")
        event = {"cwd": str(root)}
        first = stop(event)
        assert first and first["decision"] == "block" and "G1" in first["reason"]
        for _ in range(RELEASE_AFTER - 1):
            assert stop(event)

        assert stop(event) is None, "must release after six blocks with no progress"
        assert gates.run(ledger) == 0 and stop(event) is None
        card = {"name": "c", "lock": ["check.sh"], "best": 2, "target": 0, "direction": "min", "losses": 3}
        (root / ".ubench" / "climb" / "c" / "card.json").write_text(json.dumps(card))
        assert pretool({"cwd": str(root), "tool_input": {"file_path": "check.sh"}})
        assert pretool({"cwd": str(root), "tool_input": {"patch": "*** Update File: check.sh\n@@"}})
        assert pretool({"cwd": str(root), "tool_input": {"file_path": "app.py"}}) is None
        card["best"] = 0
        (root / ".ubench" / "climb" / "c" / "card.json").write_text(json.dumps(card))
        assert pretool({"cwd": str(root), "tool_input": {"file_path": "check.sh"}}) is None
        assert stop({"cwd": tempfile.gettempdir()}) is None
    print("self-test ok")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "--self-test":
        self_test()
        sys.exit(0)
    try:
        event = json.load(sys.stdin)
    except ValueError:
        event = {}

    try:
        if mode == "stop":
            answer = stop(event)
            if answer:
                print(json.dumps(answer))
        elif mode == "pretool":
            why = pretool(event)
            if why:
                print(why, file=sys.stderr)
                sys.exit(2)
    except Exception as e:  # noqa: BLE001  a broken hook must never wedge a session
        print(f"ubench hook skipped: {e}", file=sys.stderr)
