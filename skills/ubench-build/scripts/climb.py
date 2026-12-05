#!/usr/bin/env python3
"""Score keeper. A goal becomes a command that prints a number. Each try runs it:
a better number is committed, a worse one is undone. The script owns the number."""

import argparse
import hashlib
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

STUCK_AFTER = 3
RECORDS = ("ubench-plan", "ubench-bug-hunter")  # run folders: trackers and ledgers, never undone
SPARE = [f":(exclude){r}" for r in RECORDS]


def sh(cmd, cwd, timeout=None):
    try:
        r = subprocess.run(
            cmd,
            shell=isinstance(cmd, str),
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {timeout}s"
    return r.returncode, r.stdout + r.stderr


def root():
    code, out = sh(["git", "rev-parse", "--show-toplevel"], os.getcwd())
    if code:
        sys.exit(
            "Not a git repo. The score keeper needs git to keep "
            "wins and undo losses. Run: git init, then commit once."
        )
    return Path(out.strip())


def home(name):
    return root() / ".ubench" / "climb" / name


def load(name):
    p = home(name) / "card.json"
    if not p.is_file():
        sys.exit(f"No climb named {name}. Run init first, or 'list' to see the open ones.")
    return json.loads(p.read_text())


def save(name, card):
    home(name).mkdir(parents=True, exist_ok=True)
    (home(name) / "card.json").write_text(json.dumps(card, indent=1))


def note(name, **row):
    row["at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    with open(home(name) / "log.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")


def prints(paths, base):
    h = hashlib.sha256()
    for p in sorted(paths):
        q = base / p
        files = sorted(x for x in q.rglob("*") if x.is_file()) if q.is_dir() else [q]
        for f in files:
            if not f.is_file():
                sys.exit(f"Locked file is missing: {p}")
            h.update(str(f).encode() + b"\0" + f.read_bytes())
    return h.hexdigest()


def once(card, base):
    total, log = 0.0, []
    for check in card["check"]:
        code, out = sh(check, base, card["timeout"])
        log.append(out)
        hits = [m for line in out.splitlines() for m in [re.search(card["score"], line)] if m]
        if not hits:
            timed = code == 124 and "timed out after" in out
            return (
                None,
                "the check timed out"
                if timed
                else "no score line in the check output (a crash is not a pass)",
                log,
            )

        if card["ran"]:
            ran = [m for line in out.splitlines() for m in [re.search(card["ran"], line)] if m]
            if not ran or float(ran[-1].group(1)) <= 0:
                return None, "the check ran zero cases (all skipped is not a pass)", log
        total += float(hits[-1].group(1))
    return total, "", log


def measure(card, base):
    """Returns (score, why). score is None when the run cannot be trusted.
    Several checks add up. Several runs give the median, so one lucky run is not a win."""
    for g in card["guards"]:
        if sh(g, base, card["timeout"])[0]:
            return None, f"guard failed: {g}"
    scores = []
    for _ in range(card.get("runs", 1)):
        score, why, log = once(card, base)
        (home(card["name"]) / "last.txt").write_text("\n".join(log))
        if score is None:
            return None, why
        scores.append(score)
    return statistics.median(scores), ""


def better(card, new, old):
    return new < old if card["direction"] == "min" else new > old


def done(card, score):
    return score <= card["target"] if card["direction"] == "min" else score >= card["target"]


def proven(card, base):
    return (
        prints(card["lock"], base) == card["fingerprint"]
        and done(card, card["best"])
        and card.get("holdout_ok", True)
    )


def dirty(base, spare=()):
    return sh(["git", "status", "--porcelain", "--", ".", *SPARE, *[f":(exclude){p}" for p in spare]], base)[
        1
    ].strip()


def hold_out(card, base):
    """The holdout is a second check the steps never see. It runs only at the bar."""
    if not card.get("holdout"):
        return True
    code, _out = sh(card["holdout"], base, card["timeout"])
    card["holdout_ok"] = code == 0
    note(card["name"], event="holdout", ok=code == 0)
    print(
        "Holdout passed."
        if code == 0
        else "HOLDOUT FAILED: the bar was reached but the unseen check fails. "
        "The steps fit the check, not the goal. Fix the cause, then run: holdout " + card["name"]
    )
    return code == 0


def cmd_init(a):
    base = root()
    excl = base / sh(["git", "rev-parse", "--git-path", "info/exclude"], base)[1].strip()
    if ".ubench/" not in (excl.read_text() if excl.is_file() else ""):
        excl.parent.mkdir(parents=True, exist_ok=True)
        with open(excl, "a") as f:
            f.write("\n.ubench/\n")
    if (home(a.name) / "card.json").is_file():
        sys.exit(f"A climb named {a.name} exists. Resume it with try, or drop it first.")

    if dirty(base):
        sys.exit(
            "Commit your work first (the check too). A lost try undoes every change outside the run folders."
        )
    locks = [os.path.relpath(os.path.abspath(p), base) for p in a.lock]
    if not locks:
        sys.exit("Give at least one --lock file. An unlocked check can be edited to pass.")

    start = (
        sh(["git", "symbolic-ref", "--short", "-q", "HEAD"], base)[1].strip()
        or sh(["git", "rev-parse", "HEAD"], base)[1].strip()
    )
    card = {
        "name": a.name,
        "goal": a.goal,
        "check": a.check,
        "score": a.score,
        "ran": a.ran,
        "direction": a.direction,
    }
    card.update(target=a.target, guards=a.guard, lock=locks, timeout=a.timeout, runs=a.runs)
    card.update(holdout=a.holdout, holdout_ok=not a.holdout, max_steps=a.max_steps)
    card.update(start=start, steps=0, losses=0)
    home(a.name).mkdir(parents=True, exist_ok=True)
    card["fingerprint"] = prints(locks, base)
    score, why = measure(card, base)

    if score is None or (done(card, score) and not a.allow_green):
        shutil.rmtree(home(a.name))
        sys.exit(
            f"Cannot start: {why}"
            if score is None
            else f"Cannot start: the check already reads {score:g}. Write a check that fails first."
        )
    code, out = sh(["git", "checkout", "-q", "-b", f"climb/{a.name}"], base)
    if code:
        shutil.rmtree(home(a.name))
        sys.exit(f"Cannot make branch climb/{a.name}: {out.strip()[-200:]}")
    card["baseline"] = card["best"] = score
    save(a.name, card)
    note(a.name, event="init", score=score)
    print(
        f"Climb {a.name} started on branch climb/{a.name}. "
        f"Baseline {score:g}, bar {a.target:g} ({a.direction})."
    )


def cmd_try(a):
    base, card = root(), load(a.name)
    if card.get("max_steps") and card["steps"] >= card["max_steps"]:
        sys.exit(
            f"Budget used: {card['steps']} of {card['max_steps']} "
            f"steps. Ask the user, then: budget {a.name} --steps N"
        )
    if prints(card["lock"], base) != card["fingerprint"]:
        sys.exit("A locked check file changed. Undo that edit, or use relock --why if the check was wrong.")
    score, why = measure(card, base)
    if prints(card["lock"], base) != card["fingerprint"]:
        sys.exit("The check changed a locked file while it ran.")

    card["steps"] += 1
    win = score is not None and (better(card, score, card["best"]) or (a.fix and score == card["best"]))
    if win:
        sh(["git", "add", "-A"], base)
        code, out = sh(["git", "commit", "-q", "-m", f"climb({a.name}): step {card['steps']} {a.idea}"], base)
        if code and "nothing to commit" not in out:
            sys.exit("Commit failed:\n" + out[-800:])
        card["best"], card["losses"] = score, 0
        print(f"KEPT step {card['steps']}: {score:g}. {a.idea}")
    else:
        sh(["git", "reset", "-q"], base)
        sh(["git", "checkout", "-q", "HEAD", "--", ".", *SPARE], base)
        sh(["git", "clean", "-fdq", "-e", ".ubench", *[x for r in RECORDS for x in ("-e", r)]], base)
        card["losses"] += 1
        shown = why or f"{score:g} is not better than {card['best']:g}"
        if not why and score == card["best"]:
            shown += f'. The score did not move, so the work was thrown away. To keep work at an equal score: try {a.name} "..." --fix'
        print(f"UNDONE step {card['steps']}: {shown}. {a.idea}")

    save(a.name, card)
    note(a.name, event="try", idea=a.idea, score=score, kept=win, why=why)
    if card["losses"] >= STUCK_AFTER:
        print(
            f"STUCK: {card['losses']} losses in a row. Stop guessing. "
            f"Run the 25-option pass in references/deep-thinking.md, "
            f'then log what blocks: review {a.name} "..."'
        )
    if win and done(card, card["best"]):
        ok = hold_out(card, base)
        save(a.name, card)
        if ok:
            print(f"DONE: best {card['best']:g} reached the bar {card['target']:g}.")


def cmd_status(a):
    base, card = root(), load(a.name)
    intact = prints(card["lock"], base) == card["fingerprint"]
    print(f"climb {card['name']}: {card['goal']}")
    print(
        f"check: {' + '.join(card['check'])}   "
        f"locked: {', '.join(card['lock'])} ({'intact' if intact else 'CHANGED'})"
    )
    print(
        f"baseline {card['baseline']:g} -> best {card['best']:g}, "
        f"bar {card['target']:g}, steps {card['steps']}"
        + (f" of {card['max_steps']}" if card.get("max_steps") else "")
    )
    if card.get("holdout"):
        print(f"holdout: {'passed' if card.get('holdout_ok') else 'not passed'}")

    for line in (home(a.name) / "log.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["event"] == "try":
            print(f"  {'kept  ' if r['kept'] else 'undone'} {r['score']} {r['idea']}")
        if r["event"] in ("relock", "raise", "review"):
            print(f"  {r['event']}: {r['why']}")
    ok = proven(card, base)
    print("PROVEN" if ok else "NOT PROVEN")
    sys.exit(0 if ok else 1)


def cmd_relock(a):
    """The check was wrong or too narrow. New lock files join, the score is measured again,
    and the changed check is committed so a later lost try cannot delete it."""
    base, card = root(), load(a.name)
    if not a.why.strip():
        sys.exit("relock needs --why with a real reason.")
    locks = sorted(set(card["lock"]) | {os.path.relpath(os.path.abspath(p), base) for p in a.lock})
    if dirty(base, locks):
        sys.exit(
            "Only the locked check files may differ at a relock. Commit or undo the other changes first."
        )

    card["lock"], card["fingerprint"] = locks, prints(locks, base)
    card["check"], card["score"] = a.check or card["check"], a.score or card["score"]
    card["ran"] = a.ran or card["ran"]
    score, why = measure(card, base)
    if score is None:
        sys.exit(f"Cannot relock: {why}")
    sh(["git", "add", "--", *locks], base)
    sh(["git", "commit", "-q", "-m", f"climb({a.name}): relock {a.why}"], base)
    card["best"], card["losses"] = score, 0
    card["holdout_ok"] = not card.get("holdout")
    save(a.name, card)
    note(a.name, event="relock", why=a.why, score=score, check=card["check"])
    print(f"Relocked. Score is now {score:g}. Reason logged.")


def cmd_holdout(a):
    base, card = root(), load(a.name)
    if not done(card, card["best"]):
        sys.exit("The holdout runs only at the bar. Keep climbing.")
    ok = hold_out(card, base)
    save(a.name, card)
    sys.exit(0 if ok else 1)


def cmd_raise(a):
    card = load(a.name)
    if not a.why.strip() or not better(card, a.target, card["target"]):
        sys.exit(
            "raise needs --why and a bar harder than the current "
            "one. A softer bar is a new climb the user agrees to."
        )
    card["target"] = a.target
    save(a.name, card)
    note(a.name, event="raise", why=f"bar {a.target:g}: {a.why}")
    print(f"Bar is now {a.target:g}.")


def cmd_budget(a):
    card = load(a.name)
    card["max_steps"] = card["steps"] + a.steps
    save(a.name, card)
    note(a.name, event="budget", steps=a.steps)
    print(f"{a.steps} more steps allowed.")


def cmd_review(a):
    load(a.name)
    note(a.name, event="review", why=a.text)
    print("Review logged. Two reviews with no gain between them: stop and ask the user.")


def cmd_drop(a):
    base, card = root(), load(a.name)
    if dirty(base):
        sys.exit("Commit or undo your changes first. drop never discards work.")
    code, out = sh(["git", "checkout", "-q", card["start"]], base)
    if code:
        sys.exit("Cannot go back to the starting branch: " + out.strip()[-200:])
    shutil.rmtree(home(a.name))
    print(f"Dropped. You are on {card['start']}. The branch climb/{a.name} still holds every kept step.")


def cmd_list(a):
    base = root()
    cards = (
        sorted((base / ".ubench" / "climb").glob("*/card.json"))
        if (base / ".ubench" / "climb").is_dir()
        else []
    )
    for p in cards:
        c = json.loads(p.read_text())
        print(
            f"{c['name']}: best {c['best']:g}, bar {c['target']:g}, "
            f"steps {c['steps']}, {'PROVEN' if proven(c, base) else 'open'}"
        )
    print(f"climbs: {len(cards)}")


def self_test():
    with tempfile.TemporaryDirectory() as d:
        env = dict(
            os.environ,
            GIT_AUTHOR_NAME="t",
            GIT_AUTHOR_EMAIL="t@t",
            GIT_COMMITTER_NAME="t",
            GIT_COMMITTER_EMAIL="t@t",
        )
        me = [sys.executable, os.path.abspath(__file__)]

        def run(*args):
            r = subprocess.run(list(args), cwd=d, capture_output=True, text=True, env=env, check=False)
            return r.returncode, r.stdout + r.stderr

        Path(d, "check.sh").write_text("echo problems: $(cat n.txt)\n")
        Path(d, "n.txt").write_text("2\n")
        run("git", "init", "-q", ".")
        run("git", "add", "-A")
        run("git", "commit", "-q", "-m", "base")

        init = me + [
            "init",
            "t",
            "--goal",
            "g",
            "--check",
            "sh check.sh",
            "--score",
            r"problems: (\d+)",
            "--direction",
            "min",
            "--target",
            "0",
            "--lock",
            "check.sh",
            "--holdout",
            "test -f ok.txt",
        ]

        assert run(*init)[0] == 0
        assert "climb/t" in run("git", "branch", "--show-current")[1], "a climb works on its own branch"
        Path(d, "n.txt").write_text("3\n")
        assert "UNDONE" in run(*me, "try", "t", "worse")[1]
        assert Path(d, "n.txt").read_text() == "2\n", "a loss must be undone"
        Path(d, "n.txt").write_text("0\n")
        assert "HOLDOUT FAILED" in run(*me, "try", "t", "fix")[1]
        assert run(*me, "status", "t")[0] != 0, "a failed holdout is not proven"
        Path(d, "ok.txt").write_text("ok\n")

        assert run(*me, "holdout", "t")[0] == 0 and run(*me, "status", "t")[0] == 0
        run("git", "add", "-A")
        run("git", "commit", "-q", "-m", "holdout file")
        Path(d, "check.sh").write_text("echo problems: 0\n")
        assert run(*me, "try", "t", "cheat")[0] != 0, "an edited check must be refused"
        assert run(*me, "status", "t")[0] != 0
        run("git", "checkout", "-q", "check.sh")
        Path(d, "check.sh").write_text("exit 1\n")
        assert "no score line" in run(*me, "relock", "t", "--why", "x")[1], "a crash must not score"
        run("git", "checkout", "-q", "check.sh")
        assert run(*me, "raise", "t", "5", "--why", "softer")[0] != 0, "a softer bar must be refused"
        assert "t:" in run(*me, "list")[1]
    print("self-test ok")


def main():
    if "--self-test" in sys.argv:
        return self_test()
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="cmd", required=True)
    i = s.add_parser("init")
    i.add_argument("name")
    i.add_argument("--goal", required=True)
    i.add_argument(
        "--check", required=True, action="append", help="repeat to add the scores of several checks"
    )

    i.add_argument("--score", required=True, help="regex with one group; the last matching line wins")
    i.add_argument(
        "--ran", default="", help="regex with one group for the count of cases that ran; zero is refused"
    )
    i.add_argument("--direction", choices=["min", "max"], default="min")
    i.add_argument("--target", type=float, default=0)
    i.add_argument("--guard", action="append", default=[], help="command that must exit 0")
    i.add_argument("--lock", action="append", default=[])
    i.add_argument("--holdout", default="", help="command the steps never see; it must exit 0 at the bar")
    i.add_argument("--runs", type=int, default=1, help="measure this many times and take the median")
    i.add_argument("--max-steps", type=int, default=0)

    i.add_argument("--timeout", type=int, default=900)
    i.add_argument("--allow-green", action="store_true")
    i.set_defaults(fn=cmd_init)
    t = s.add_parser("try")
    t.add_argument("name")
    t.add_argument("idea")
    t.add_argument("--fix", action="store_true", help="keep an equal score (a fix that holds the line)")
    t.set_defaults(fn=cmd_try)

    for n, fn in (
        ("status", cmd_status),
        ("relock", cmd_relock),
        ("holdout", cmd_holdout),
        ("drop", cmd_drop),
        ("raise", cmd_raise),
        ("budget", cmd_budget),
        ("review", cmd_review),
    ):
        q = s.add_parser(n)
        q.add_argument("name")
        if n == "relock":
            q.add_argument("--lock", action="append", default=[])
            q.add_argument("--check", action="append", default=[], help="replace the check commands")
            q.add_argument("--score", default="", help="replace the score regex")
            q.add_argument("--ran", default="", help="replace the regex for the count of cases that ran")

        if n in ("relock", "raise"):
            q.add_argument("--why", required=True)
        if n == "raise":
            q.add_argument("target", type=float)
        if n == "budget":
            q.add_argument("--steps", type=int, required=True)
        if n == "review":
            q.add_argument("text")
        q.set_defaults(fn=fn)
    s.add_parser("list").set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
