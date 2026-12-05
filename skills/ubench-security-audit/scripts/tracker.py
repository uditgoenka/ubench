#!/usr/bin/env python3
"""Tracker. Numbered run folders, a Tasks.md table and a bugs.csv ledger.
The script owns ids, status changes and counts, so a tracker cannot drift by hand."""

import csv
import re
import subprocess
import sys
import tempfile
from pathlib import Path

KINDS = {"plan": "ubench-plan", "hunt": "ubench-bug-hunter"}
TASK_HEAD = "| id | phase | task | status | proof |\n|---|---|---|---|---|\n"
TASK_STATES = ("todo", "doing", "done", "dropped")
BUG_COLS = [
    "id",
    "area",
    "origin",
    "status",
    "issue",
    "how_reproduced",
    "fix_commit",
    "fix_verified",
    "climb",
    "prevention",
    "property_test",
]

BUG_STATES = ("suspected", "reproduced", "fixed", "rejected")
NEEDS = {
    "suspected": [],
    "reproduced": ["how_reproduced"],
    "rejected": ["how_reproduced"],
    "fixed": ["how_reproduced", "fix_verified", "prevention"],
}


def new(kind, slug, root="."):
    base = Path(root) / KINDS[kind]
    base.mkdir(parents=True, exist_ok=True)
    nums = [int(m.group(1)) for p in base.iterdir() for m in [re.match(r"(\d+)-", p.name)] if m]
    name = re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-")
    d = base / f"{max(nums, default=0) + 1:02d}-{name}"
    d.mkdir()
    (d / "Tasks.md").write_text(f"# Tasks: {slug}\n\n{TASK_HEAD}")
    if kind == "hunt":
        save_bugs(d / "bugs.csv", [])
    return d


def tasks(path):
    out = []
    for line in Path(path).read_text().splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) == 5 and re.fullmatch(r"T\d+", c[0]):
            out.append(c)
    return out


def save_tasks(path, rows):
    keep = [l for l in Path(path).read_text().splitlines() if not re.match(r"\|\s*T\d+\s*\|", l)]
    Path(path).write_text("\n".join(keep + ["| " + " | ".join(r) + " |" for r in rows]) + "\n")


def clean(text):
    return " ".join(text.replace("|", "/").split())


def add(path, phase, title):
    rows = tasks(path)
    rows.append([f"T{len(rows) + 1:02d}", clean(phase), clean(title), "todo", ""])
    save_tasks(path, rows)
    return rows[-1][0]


def set_task(path, tid, state, proof=""):
    if state not in TASK_STATES:
        sys.exit(f"status must be one of {', '.join(TASK_STATES)}")
    if state in ("done", "dropped") and not proof.strip():
        sys.exit(f"'{state}' needs proof: the command and result for done, the reason for dropped")
    rows = tasks(path)
    hit = [r for r in rows if r[0] == tid]
    if not hit:
        sys.exit(f"no task {tid}")
    hit[0][3], hit[0][4] = state, clean(proof) or hit[0][4]
    save_tasks(path, rows)


def task_status(path):
    rows = tasks(path)
    count = {s: sum(r[3] == s for r in rows) for s in TASK_STATES}
    for r in rows:
        if r[3] != "done":
            print(f"{r[3]:8} {r[0]} {r[2]}" + (f" [{r[4]}]" if r[4] else ""))
    print(f"tasks: {len(rows)}  done: {count['done']}  dropped: {count['dropped']}")
    print(f"open: {count['todo'] + count['doing']}")
    return 0 if rows and count["todo"] + count["doing"] == 0 else 1


def progress(path):
    """One line a user can read at a glance. Done and dropped tasks are closed."""
    rows = tasks(path)
    closed = sum(r[3] in ("done", "dropped") for r in rows)
    fill = 20 * closed // len(rows) if rows else 0
    pct = 100 * closed // len(rows) if rows else 0
    print(f"progress: [{'#' * fill}{'-' * (20 - fill)}] {closed}/{len(rows)} {pct}%")
    return 0 if rows and closed == len(rows) else 1


def bugs(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def save_bugs(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=BUG_COLS)
        w.writeheader()
        w.writerows(rows)


def fields(pairs):
    out = dict(p.split("=", 1) for p in pairs if "=" in p)
    unknown = [k for k in out if k not in BUG_COLS or k == "id"]
    if unknown:
        sys.exit(f"unknown field(s): {', '.join(unknown)}. Fields: {', '.join(BUG_COLS[1:])}")
    return out


def check_bug(row):
    if row["status"] not in BUG_STATES:
        sys.exit(f"status must be one of {', '.join(BUG_STATES)}")
    missing = [k for k in ["area", "origin", "issue"] + NEEDS[row["status"]] if not row[k].strip()]
    if missing:
        sys.exit(f"'{row['status']}' needs: {', '.join(missing)}")


def bug_add(path, pairs):
    rows = bugs(path)
    row = dict({c: "" for c in BUG_COLS}, status="suspected", **fields(pairs))
    row["id"] = f"B{len(rows) + 1:03d}"
    check_bug(row)
    save_bugs(path, rows + [row])
    return row["id"]


def still_fails(path, row):
    """Runs the reproduction from the repo root. It exits non-zero while the bug is there."""
    here = Path(path).resolve().parent
    top = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], cwd=here, capture_output=True, text=True, check=False
    )
    cwd = top.stdout.strip() if top.returncode == 0 and top.stdout.strip() else "."
    try:
        run = subprocess.run(
            row["how_reproduced"],
            # nosemgrep: python.lang.security.audit.subprocess-shell-true.subprocess-shell-true
            shell=True,
            cwd=cwd,
            capture_output=True,
            timeout=900,
            check=False,
        )  # ubench-ignore: the user's own command
        return run.returncode != 0
    except subprocess.TimeoutExpired:
        return True


def bug_set(path, bid, pairs):
    rows = bugs(path)
    hit = [r for r in rows if r["id"] == bid]
    if not hit:
        sys.exit(f"no bug {bid}")
    was = hit[0]["status"]
    hit[0].update(fields(pairs))
    check_bug(hit[0])
    if hit[0]["status"] == "fixed" and was != "fixed" and still_fails(path, hit[0]):
        sys.exit(
            f"{bid} is not fixed: its reproduction still fails ({hit[0]['how_reproduced']}). "
            "how_reproduced must be a command that exits 0 once the bug is gone."
        )
    save_bugs(path, rows)


def repro(path):
    """The hunt score: how many reproduced or fixed bugs still fail their reproduction."""
    rows = [r for r in bugs(path) if r["status"] in ("reproduced", "fixed") and r["how_reproduced"].strip()]
    failing = [r for r in rows if still_fails(path, r)]
    for r in failing:
        print(f"FAILING {r['id']} [{r['status']}] {r['how_reproduced']}")
    print(f"ran: {len(rows)}")
    print(f"failing: {len(failing)}")
    return 1 if failing else 0


def bug_status(path):
    rows = bugs(path)
    count = {s: sum(r["status"] == s for r in rows) for s in BUG_STATES}
    for r in rows:
        if r["status"] in ("suspected", "reproduced"):
            print(f"{r['status']:10} {r['id']} [{r['area']}] {r['issue'][:90]}")
    print("bugs: " + "  ".join(f"{s}: {n}" for s, n in count.items()))
    print(f"unfixed: {count['reproduced']}")
    print(f"suspected: {count['suspected']}")
    return 0 if count["suspected"] == 0 else 1


def self_test():
    with tempfile.TemporaryDirectory() as d:
        a, b = new("plan", "Add Refunds!", d), new("plan", "second", d)
        assert a.name == "01-add-refunds" and b.name == "02-second"
        t = a / "Tasks.md"
        assert add(t, "build", "write | the thing") == "T01" and add(t, "build", "two") == "T02"
        assert task_status(t) == 1
        set_task(t, "T01", "done", "npm test: 12 passed")
        set_task(t, "T02", "dropped", "user cut it")
        assert task_status(t) == 0 and "write / the thing" in t.read_text()
        try:
            set_task(t, "T01", "done")
            raise AssertionError("done without proof must be refused")
        except SystemExit:
            pass

        h = new("hunt", "billing", d) / "bugs.csv"
        assert bug_add(h, ["area=billing", "origin=review", "issue=double charge on retry"]) == "B001"
        assert bug_status(h) == 1
        try:
            bug_set(h, "B001", ["status=fixed"])
            raise AssertionError("fixed without proof must be refused")
        except SystemExit:
            pass
        bug_set(h, "B001", ["status=reproduced", "how_reproduced=test -f fixed.flag"])
        assert bug_status(h) == 0 and repro(h) == 1
        proof = ["status=fixed", "fix_verified=flag exists", "prevention=guard"]
        try:
            bug_set(h, "B001", proof)
            raise AssertionError("fixed while the reproduction still fails must be refused")
        except SystemExit:
            pass
        bug_set(h, "B001", ["how_reproduced=test -d ."] + proof)
        assert repro(h) == 0
    print("self-test ok")


USAGE = """usage:
  tracker.py new plan|hunt SLUG [ROOT]
  tracker.py add TASKS.md PHASE "TASK"
  tracker.py set TASKS.md ID todo|doing|done|dropped ["PROOF"]
  tracker.py status TASKS.md
  tracker.py progress TASKS.md  prints one bar line; exits 0 at 100%
  tracker.py bug BUGS.csv area=.. origin=.. issue=..
  tracker.py bugset BUGS.csv ID field=value ...
  tracker.py bugs BUGS.csv
  tracker.py repro BUGS.csv     runs every reproduction, prints 'failing: N'"""

if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif len(a) >= 3 and a[0] == "new" and a[1] in KINDS:
        print(new(a[1], a[2], *a[3:4]))
    elif len(a) == 4 and a[0] == "add":
        print(add(a[1], a[2], a[3]))
    elif len(a) in (4, 5) and a[0] == "set":
        set_task(a[1], a[2], a[3], *a[4:5])
        print(f"{a[2]} is now {a[3]}")
    elif len(a) == 2 and a[0] in ("status", "progress"):
        sys.exit((task_status if a[0] == "status" else progress)(a[1]))

    elif len(a) >= 3 and a[0] == "bug":
        print(bug_add(a[1], a[2:]))
    elif len(a) >= 4 and a[0] == "bugset":
        bug_set(a[1], a[2], a[3:])
    elif len(a) == 2 and a[0] == "bugs":
        sys.exit(bug_status(a[1]))
    elif len(a) == 2 and a[0] == "repro":
        sys.exit(repro(a[1]))
    else:
        sys.exit(USAGE)
