#!/usr/bin/env python3
"""End-to-end check. Runs the command flows the three skills document, in a
throwaway git repo that has no ignore rules, and counts what does not hold.
Prints 'e2e problems: N'."""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
S = HERE / "skills" / "ustack-build" / "scripts"
ENV = dict(
    os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t"
)
problems = []


def run(cwd, *args, stdin=None):
    r = subprocess.run(
        [str(a) for a in args], cwd=cwd, capture_output=True, text=True, env=ENV, input=stdin, check=False
    )
    return r.returncode, r.stdout + r.stderr


def py(cwd, script, *args, stdin=None):
    return run(cwd, sys.executable, S / script, *args, stdin=stdin)


def want(ok, what):
    if not ok:
        problems.append(what)


def repo(d):
    run(d, "git", "init", "-q", ".")
    Path(d, "n.txt").write_text("2\n")
    Path(d, "check.sh").write_text("echo failed: $(cat n.txt)\necho ran: 1\n")
    run(d, "git", "add", "-A")
    run(d, "git", "commit", "-q", "-m", "base")


def climb_init(d, name, *extra, check="sh check.sh", score=r"failed: (\d+)"):
    return py(d, "climb.py", "init", name, "--goal", "g", "--check", check, "--score", score, *extra)


def init(d, name):
    return climb_init(d, name, "--ran", r"ran: (\d+)", "--target", "0", "--lock", "check.sh")


def plan_folder(d, name):
    repo(d)
    py(d, "tracker.py", "new", "plan", name)
    return Path(d, "ustack-plan", f"01-{name}")


def build_flow():
    with tempfile.TemporaryDirectory() as d:
        folder = plan_folder(d, "demo")
        want(folder.is_dir(), "build: tracker new plan did not make ustack-plan/01-demo")
        tasks = folder / "Tasks.md"
        py(d, "tracker.py", "add", tasks, "build", "slice one")
        gates = folder / "GATES.md"
        gates.write_text("- [ ] G1: check is green\n  RUN: sh check.sh\n  WANT: failed: 0\n")
        want(py(d, "gates.py", "lint", gates)[0] == 0, "build: gates.py lint refused a plain ledger")

        Path(d, ".ustack").mkdir()
        Path(d, ".ustack", "active").write_text("ustack-plan/01-demo/GATES.md\n")
        code, out = init(d, "demo")
        want(
            code == 0,
            "build: climb init refused a tree whose only changes are the run folder: " + out.strip()[:120],
        )
        py(d, "tracker.py", "set", tasks, "T01", "doing")
        Path(d, "n.txt").write_text("5\n")
        code, out = py(d, "climb.py", "try", "demo", "worse")
        want("UNDONE" in out, "build: a worse try was not undone")

        want(Path(d, "n.txt").read_text() == "2\n", "build: product file not restored after a loss")
        want(
            tasks.is_file() and "doing" in tasks.read_text(),
            "build: Tasks.md lost its 'doing' row after a losing try",
        )
        want(gates.is_file(), "build: GATES.md was deleted by a losing try")
        Path(d, "n.txt").write_text("0\n")
        code, out = py(d, "climb.py", "try", "demo", "fix", "--fix")
        want("KEPT" in out, "build: a winning try was not kept")
        want(py(d, "gates.py", "run", gates)[0] == 0, "build: gates.py run did not pass a met gate")
        want("PROOF:" in gates.read_text(), "build: gates.py run wrote no PROOF line")
        want(proven(d, "demo"), "build: status is not PROVEN at target")
        py(d, "tracker.py", "set", tasks, "T01", "done", "sh check.sh -> failed: 0")
        want("open: 0" in py(d, "tracker.py", "status", tasks)[1], "build: tracker status is not open: 0")
        code, out = py(d, "hook.py", "stop", stdin=f'{{"cwd": "{d}"}}')
        want(code == 0 and not out.strip(), "build: stop hook still blocks after every gate is met")


def hunt_flow():
    with tempfile.TemporaryDirectory() as d:
        repo(d)
        py(d, "tracker.py", "new", "hunt", "demo")
        csv = Path(d, "ustack-bug-hunter", "01-demo", "bugs.csv")
        want(csv.is_file(), "hunt: tracker new hunt made no bugs.csv")
        py(d, "tracker.py", "bug", csv, "area=billing", "origin=raw-write", "issue=write skips the guard")
        code, out = py(
            d, "tracker.py", "bugset", csv, "B001", "status=reproduced", "how_reproduced=sh check.sh"
        )
        want(code == 0, "hunt: bugset reproduced failed: " + out.strip()[:120])

        code, out = init(d, "B001")
        want(code == 0, "hunt: climb init refused a tree whose only changes are the run folder")
        Path(d, "n.txt").write_text("9\n")
        py(d, "climb.py", "try", "B001", "worse")
        want(
            csv.is_file() and "reproduced" in csv.read_text(),
            "hunt: bugs.csv lost its rows after a losing try",
        )
        Path(d, "n.txt").write_text("0\n")
        py(d, "climb.py", "try", "B001", "fix the cause")

        code, out = py(
            d,
            "tracker.py",
            "bugset",
            csv,
            "B001",
            "status=fixed",
            "fix_commit=abc",
            "fix_verified=sh check.sh -> 0",
            "prevention=guard in the owner function",
            "climb=B001",
        )
        want(code == 0 and "fixed" in csv.read_text(), "hunt: bugset fixed failed: " + out.strip()[:120])


def quiet_hook():
    with tempfile.TemporaryDirectory() as d:
        repo(d)
        for mode in ("stop", "pretool"):
            code, out = py(d, "hook.py", mode, stdin=f'{{"cwd": "{d}"}}')
            want(code == 0 and not out.strip(), f"hook: {mode} is not silent in a repo with no run")


ARCH = (
    "## Layers\n| layer | path | may use |\n|---|---|---|\n"
    "| domain | src/domain | nothing |\n| app | src/app | domain |\n"
)
MACHINE = (
    "## Machine: Order\nstart: draft\nend: paid, cancelled\nstored: draft, sent, paid, cancelled\n"
    "| from | event | guard | to |\n|---|---|---|---|\n| draft | send | has items | sent |\n"
    "| sent | pay | amount matches | paid |\n| sent | cancel | | cancelled |\n"
)


def plan_flow():
    with tempfile.TemporaryDirectory() as d:
        folder = plan_folder(d, "orders")
        (folder / "04-architecture.md").write_text(ARCH)
        (folder / "05-state-machines.md").write_text(MACHINE)
        code, out = py(d, "arch.py", "check", folder / "04-architecture.md", "--plan")
        want(
            code == 0 and "boundary problems: 0" in out,
            "plan: arch.py --plan refused the documented Layers table",
        )

        (folder / "bad-arch.md").write_text(ARCH.replace("| nothing |", "| app |"))
        want(
            py(d, "arch.py", "check", folder / "bad-arch.md", "--plan")[0] != 0,
            "plan: arch.py --plan passed a dependency cycle",
        )
        code, out = py(d, "machine.py", "check", folder / "05-state-machines.md")
        want(code == 0 and "machine problems: 0" in out, "plan: machine.py refused the documented table")
        (folder / "bad-machine.md").write_text(MACHINE.replace("| sent | cancel | | cancelled |\n", ""))
        want(
            py(d, "machine.py", "check", folder / "bad-machine.md")[0] != 0,
            "plan: machine.py passed a table with a hole",
        )

        gates = folder / "GATES.md"
        gates.write_text(
            f"- [ ] G1: Order table has no holes\n  RUN: python3 {S}/machine.py "
            f"check ustack-plan/01-orders/05-state-machines.md\n"
            "  WANT: machine problems: 0\n- [ ] G2: A user sees the empty state\n  MANUAL: (not done yet)\n"
        )
        want(py(d, "gates.py", "lint", gates)[0] == 0, "plan: gates.py lint refused the documented ledger")
        py(d, "gates.py", "run", gates)
        text = gates.read_text()
        want(
            "- [x] G1" in text and "- [ ] G2" in text,
            "plan: the documented G1 line does not run from the repo root, or a manual gate was ticked",
        )
        py(d, "tracker.py", "add", folder / "Tasks.md", "build", "S1: send an order end to end (G1)")
        want(
            "open: 1" in py(d, "tracker.py", "status", folder / "Tasks.md")[1],
            "plan: tracker status does not count the open task",
        )


def parallel_flow():
    with tempfile.TemporaryDirectory() as top:
        d, w = str(Path(top, "main")), str(Path(top, "side"))
        Path(d).mkdir()
        repo(d)
        run(d, "git", "worktree", "add", "-q", "-b", "side", w)
        want(
            init(d, "one")[0] == 0 and init(w, "two")[0] == 0,
            "parallel: two climbs in two worktrees did not both start",
        )
        Path(w, "n.txt").write_text("1\n")

        Path(d, "n.txt").write_text("7\n")
        want(
            "UNDONE" in py(d, "climb.py", "try", "one", "worse")[1],
            "parallel: the losing climb was not undone",
        )
        want(
            Path(w, "n.txt").read_text() == "1\n",
            "parallel: a loss in one worktree undid the other worktree's edit",
        )
        for where, name in ((d, "one"), (w, "two")):
            Path(where, "n.txt").write_text("0\n")
            py(where, "climb.py", "try", name, "fix")
            want(
                py(where, "climb.py", "status", name)[1].strip().endswith("PROVEN"),
                f"parallel: climb {name} is not PROVEN",
            )


def sha(d, ref="HEAD"):
    return run(d, "git", "rev-parse", ref)[1].strip()


def branch(d):
    return run(d, "git", "symbolic-ref", "--short", "HEAD")[1].strip()


def proven(d, name):
    return py(d, "climb.py", "status", name)[1].strip().endswith("\nPROVEN")


def plan_climb():
    with tempfile.TemporaryDirectory() as d:
        repo(d)
        start, tip = branch(d), sha(d)
        py(d, "tracker.py", "new", "plan", "orders")
        rel = "ustack-plan/01-orders"
        f = Path(d, rel)
        (f / "01-brief.md").write_text("# Brief\nOutcome: orders can be sent\n")
        check = f"{sys.executable} {S}/gates.py plan {rel}"

        code, out = climb_init(
            d, "plan-orders", "--lock", f"{rel}/01-brief.md", check=check, score=r"plan problems: (\d+)"
        )

        want(code == 0, "plan climb: init did not start red on a fresh plan folder: " + out.strip()[-160:])
        want(branch(d) == "climb/plan-orders", "plan climb: the climb did not get its own branch")
        (f / "04-architecture.md").write_text(ARCH)
        (f / "05-state-machines.md").write_text(MACHINE)
        want(
            "KEPT" in py(d, "climb.py", "try", "plan-orders", "architecture and machines")[1],
            "plan climb: a step that lowers the plan score was not kept",
        )
        for n in ("02-decisions.md", "03-glossary.md", "08-solution.md", "09-test-plan.md"):
            (f / n).write_text("x\n")

        (f / "06-user-stories.md").write_text(
            "S1. As a buyer, I want to send an order, so that it ships.\n    Accept: status reads sent\n"
            "    Machine: Order (send)      Gate: G1\n"
        )
        (f / "GATES.md").write_text(
            f"- [ ] G1: Order table has no holes\n  RUN: "
            f"python3 {S}/machine.py check {rel}/05-state-machines.md\n"
            "  WANT: machine problems: 0\n"
        )

        want(
            "plan problems: 1" in py(d, "gates.py", "plan", rel)[1],
            "plan climb: a story with no task row is not counted as one problem",
        )
        py(d, "tracker.py", "add", f / "Tasks.md", "build", "S1: send an order end to end (G1)")
        py(d, "climb.py", "try", "plan-orders", "the rest of the plan")
        want(proven(d, "plan-orders"), "plan climb: a full plan is not PROVEN")
        want(sha(d, start) == tip, "plan climb: kept steps landed on the starting branch")
        (f / "01-brief.md").write_text("changed\n")
        want(
            py(d, "climb.py", "try", "plan-orders", "edit the brief")[0] != 0,
            "plan climb: an edited confirmed brief was not refused",
        )
    with tempfile.TemporaryDirectory() as d:
        code, out = init(d, "x")
        want(
            "git init" in out and "Traceback" not in out,
            "plan climb: a folder with no git repo does not say to run git init",
        )


def hunt_climb():
    with tempfile.TemporaryDirectory() as d:
        repo(d)
        for n in ("a", "b"):
            Path(d, f"{n}.txt").write_text("bad\n")

        Path(d, "ta.sh").write_text("grep -q good a.txt\n")
        run(d, "git", "add", "a.txt", "b.txt", "ta.sh")
        run(d, "git", "commit", "-q", "-m", "first reproduction")
        py(d, "tracker.py", "new", "hunt", "demo")
        rel = "ustack-bug-hunter/01-demo/bugs.csv"
        py(d, "tracker.py", "bug", rel, "area=a", "origin=raw-write", "issue=a is bad")
        py(d, "tracker.py", "bugset", rel, "B001", "status=reproduced", "how_reproduced=sh ta.sh")

        code, out = climb_init(
            d,
            "hunt",
            "--ran",
            r"ran: (\d+)",
            "--lock",
            "ta.sh",
            check=f"{sys.executable} {S}/tracker.py repro {rel}",
            score=r"failing: (\d+)",
        )

        want(
            code == 0 and "Baseline 1" in out,
            "hunt climb: the count of failing reproductions is not the score: " + out.strip()[-160:],
        )
        py(d, "tracker.py", "bug", rel, "area=b", "origin=lost-race", "issue=b is bad")
        py(d, "tracker.py", "bugset", rel, "B002", "status=reproduced", "how_reproduced=sh tb.sh")
        Path(d, "tb.sh").write_text("grep -q good b.txt\n")
        code, out = py(d, "climb.py", "relock", "hunt", "--why", "found B002", "--lock", "tb.sh")
        want(
            "now 2" in out,
            "hunt climb: a new reproduction did not raise the score through relock: " + out.strip()[-160:],
        )

        want(
            "tb.sh" not in run(d, "git", "status", "--porcelain")[1],
            "hunt climb: relock left the new test uncommitted, so a lost try deletes it",
        )
        fixed = (
            "status=fixed",
            "fix_commit=abc",
            "fix_verified=sh ta.sh passes",
            "prevention=guard",
            "climb=hunt",
        )

        want(
            py(d, "tracker.py", "bugset", rel, "B001", *fixed)[0] != 0,
            "hunt climb: a bug was marked fixed while its reproduction still fails",
        )
        Path(d, "a.txt").write_text("good\n")
        want(
            "KEPT" in py(d, "climb.py", "try", "hunt", "B001: fix a")[1],
            "hunt climb: a fix that lowers the count was not kept",
        )
        want(
            py(d, "tracker.py", "bugset", rel, "B001", *fixed)[0] == 0,
            "hunt climb: a proven fix could not be marked fixed",
        )
        want(not proven(d, "hunt"), "hunt climb: PROVEN while one reproduction still fails")
        Path(d, "b.txt").write_text("good\n")
        py(d, "climb.py", "try", "hunt", "B002: fix b")
        want(proven(d, "hunt"), "hunt climb: not PROVEN after every reproduction passes")
        want("hunt" in py(d, "climb.py", "list")[1], "keeper: list does not show the climb")


def survivor_flow():
    with tempfile.TemporaryDirectory() as d:
        repo(d)
        Path(d, "tests").mkdir()
        Path(d, "check.sh").write_text((HERE / "scripts" / "fixtures" / "check-loop.sh").read_text())
        for n in ("a", "b"):
            Path(d, f"{n}.txt").write_text("bad\n")

        Path(d, "tests", "ta.sh").write_text("grep -q good a.txt\n")
        run(d, "git", "add", "-A")
        run(d, "git", "commit", "-q", "-m", "slice")
        climb_init(d, "demo", "--lock", "check.sh", "--lock", "tests")
        Path(d, "a.txt").write_text("good\n")
        py(d, "climb.py", "try", "demo", "fix a")
        want(proven(d, "demo"), "build: not PROVEN after the first slice")

        Path(d, "tests", "tb.sh").write_text("grep -q good b.txt\n")
        _code, out = py(d, "climb.py", "relock", "demo", "--why", "mutation survivor: b is never checked")
        want(
            "now 1" in out and not proven(d, "demo"),
            "build: a survivor's new test did not send the score back to red",
        )
        want(
            not run(d, "git", "status", "--porcelain")[1].strip(),
            "build: relock left the new test uncommitted",
        )
        Path(d, "b.txt").write_text("good\n")
        py(d, "climb.py", "try", "demo", "fix b")
        want(proven(d, "demo"), "build: not PROVEN after the survivor is fixed")


def keeper_flow():
    with tempfile.TemporaryDirectory() as d:
        repo(d)
        start = branch(d)
        code, out = climb_init(
            d,
            "k",
            "--check",
            "sh check.sh",
            "--ran",
            r"ran: (\d+)",
            "--lock",
            "check.sh",
            "--holdout",
            "test -f ok.txt",
            "--max-steps",
            "1",
            "--runs",
            "2",
        )

        want(
            code == 0 and "Baseline 4" in out,
            "keeper: two checks did not add their scores: " + out.strip()[-160:],
        )
        Path(d, "n.txt").write_text("0\n")
        want(
            "HOLDOUT FAILED" in py(d, "climb.py", "try", "k", "fix")[1],
            "keeper: the bar was reached but the holdout was not run",
        )
        want(not proven(d, "k"), "keeper: PROVEN while the holdout fails")
        Path(d, "ok.txt").write_text("ok\n")

        py(d, "climb.py", "holdout", "k")
        want(proven(d, "k"), "keeper: not PROVEN after the holdout passes")
        want(
            "Budget used" in py(d, "climb.py", "try", "k", "one more")[1],
            "keeper: a step limit did not stop the next try",
        )
        py(d, "climb.py", "budget", "k", "--steps", "2")
        want(
            "Budget used" not in py(d, "climb.py", "try", "k", "one more")[1],
            "keeper: budget did not give more steps",
        )
        want(
            py(d, "climb.py", "review", "k", "the check is too coarse")[0] == 0
            and "review" in py(d, "climb.py", "status", "k")[1],
            "keeper: a blocker review is not logged",
        )
        py(d, "climb.py", "drop", "k")
        want(branch(d) == start, "keeper: drop did not go back to the starting branch")

    with tempfile.TemporaryDirectory() as d:
        repo(d)
        climb_init(d, "r", "--target", "1", "--lock", "check.sh")

        Path(d, "n.txt").write_text("1\n")
        py(d, "climb.py", "try", "r", "half")
        want(proven(d, "r"), "keeper: not PROVEN at the first bar")
        py(d, "climb.py", "raise", "r", "0", "--why", "harder bar")
        want(not proven(d, "r"), "keeper: raise did not set a harder bar")


def convert_flow():
    """The convert skill's score: red on an empty redesign folder, PROVEN when the six files hold."""
    with tempfile.TemporaryDirectory() as d:
        folder = plan_folder(d, "shop")
        rel = "ustack-plan/01-shop/architecture-redesign"
        (folder / "architecture-redesign").mkdir()
        Path(d, rel, "00-scope.md").write_text("root: .\n")
        check = f"{sys.executable} {S}/gates.py redesign {rel}"
        code, out = climb_init(
            d, "convert-shop", "--lock", f"{rel}/00-scope.md", check=check, score=r"redesign problems: (\d+)"
        )
        want(code == 0, "convert: an empty redesign folder did not start red: " + out.strip()[-160:])

        for n in ("01-inventory.md", "03-patterns.md", "05-kill-list.md", "06-roadmap.md"):
            Path(d, rel, n).write_text("x\n")
        Path(d, rel, "04-before-after.md").write_text(ARCH)
        Path(d, rel, "02-core-issues.md").write_text("| C1 | five writers | no owner | everywhere | bugs |\n")
        py(d, "climb.py", "try", "convert-shop", "six files")
        want(not proven(d, "convert-shop"), "convert: a core issue with no path:line evidence was accepted")

        Path(d, rel, "02-core-issues.md").write_text("| C1 | five writers | no owner | src/a.py:8 | bugs |\n")
        py(d, "climb.py", "try", "convert-shop", "evidence")
        want(proven(d, "convert-shop"), "convert: a whole redesign folder is not PROVEN")
        want(
            "is missing" in py(d, "gates.py", "plan", folder)[1],
            "convert: the redesign folder was counted as a plan",
        )


CLIMB_PHASES = {
    "ustack-convert": (1, 2, 3),
    "ustack-plan": (1, 2, 3),
    "ustack-build": (1, 2, 3, 4, 5, 6),
    "ustack-bug-hunter": (1, 3, 4, 5, 6),
}


def keeper_wiring():
    shared = HERE / "shared" / "references" / "score-keeper.md"
    for name, phases in CLIMB_PHASES.items():
        d = HERE / "skills" / name
        text = (d / "SKILL.md").read_text()
        ref = d / "references" / "score-keeper.md"
        want(
            shared.is_file() and ref.is_file() and shared.read_bytes() == ref.read_bytes(),
            f"wiring: {name} has no score-keeper.md, or it differs from shared",
        )
        want("references/score-keeper.md" in text, f"wiring: {name} SKILL.md does not link score-keeper.md")
        for phrase in ("climb.py list", "climb.py init", "climb.py status"):
            want(phrase in text, f"wiring: {name} SKILL.md never runs {phrase}")
        parts = re.split(r"^## Phase (\d+)", text, flags=re.MULTILINE)
        body = {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}
        for n in phases:
            want("climb.py" in body.get(n, ""), f"wiring: {name} Phase {n} does not use the score keeper")

    plan = (HERE / "skills" / "ustack-plan" / "SKILL.md").read_text()
    want("gates.py plan" in plan, "wiring: the plan skill has no command that prints the plan score")
    hunter = (HERE / "skills" / "ustack-bug-hunter" / "SKILL.md").read_text()
    want(
        "tracker.py repro" in hunter and "relock" in hunter,
        "wiring: the hunter does not score failing reproductions or relock on a new bug",
    )


def phase(skill, n):
    parts = re.split(
        r"^## Phase (\d+)", (HERE / "skills" / skill / "SKILL.md").read_text(), flags=re.MULTILINE
    )
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}.get(n, "")


def ref(skill, name):
    p = HERE / "skills" / skill / "references" / name
    return p.read_text() if p.is_file() else ""


def fresh_project():
    def verdict(d):
        return py(d, "arch.py", "fresh", d)[1]

    with tempfile.TemporaryDirectory() as d:
        want("project: new" in verdict(d), "fresh: an empty folder is not read as a new project")
        Path(d, "README.md").write_text("# idea\n")
        Path(d, ".gitignore").write_text("node_modules\n")
        py(d, "tracker.py", "new", "plan", "idea")
        want(
            "project: new" in verdict(d),
            "fresh: notes and a plan folder alone make the project read as existing",
        )
        Path(d, "package.json").write_text("{}\n")
        want("project: existing" in verdict(d), "fresh: a folder with a manifest is read as a new project")

    with tempfile.TemporaryDirectory() as d:
        Path(d, "src").mkdir()
        Path(d, "src", "app.py").write_text("print(1)\n")
        want("project: existing" in verdict(d), "fresh: a folder with source code is read as a new project")
    with tempfile.TemporaryDirectory() as d:
        repo(d)
        for n in range(3):
            Path(d, "n.txt").write_text(f"{n}\n")
            run(d, "git", "commit", "-qam", f"c{n}")

        Path(d, "lib").mkdir()
        Path(d, "lib", "a.ts").write_text("export const a = 1\n")
        run(d, "git", "add", "-A")
        run(d, "git", "commit", "-qm", "code")
        run(d, "git", "rm", "-rq", "lib")
        run(d, "git", "commit", "-qm", "gone")
        want(
            "project: existing" in verdict(d),
            "fresh: a repo whose history holds source code is read as a new project",
        )

    p1, stack = phase("ustack-plan", 1), ref("ustack-plan", "new-project.md")
    want(
        "arch.py fresh" in p1 and "new-project.md" in p1,
        "fresh: plan Phase 1 does not run the new-project verdict before the confirm gate",
    )
    for mark in ("solid-js", "@ui-sdk/solid", "@effect/ui", "npm view", "project: new", "peer"):
        want(mark in stack, f"fresh: new-project.md lacks '{mark}'")
    want(
        re.search(r"says no|opt out", stack) and re.search(r"never .*(feature|change)", stack),
        "fresh: new-project.md does not give the opt-out, or "
        "does not bar the default from a feature or a change",
    )
    want(
        "chosen stack" in ref("ustack-build", "frontend.md"),
        "fresh: the build frontend reference ignores the stack the plan chose",
    )


BAD_SHAPE = (HERE / "scripts" / "fixtures" / "bad-shape.txt").read_text()


def scan_flow():
    with tempfile.TemporaryDirectory() as d:
        Path(d, "bad.py").write_text(BAD_SHAPE)
        Path(d, "ok.py").write_text("def add(a, b):\n    return a + b\n")
        code, out = py(d, "scan.py", "shape", "bad.py")
        for kind in ("deep_nesting", "comment_echo", "repetitive_structure", "duplicate_block"):
            want(kind in out, f"shape: {kind} was not found in a file that has it")
        want(
            code != 0 and re.search(r"shape problems: [4-9]", out),
            "shape: a bad file did not fail with a count",
        )
        code, out = py(d, "scan.py", "shape", "ok.py")
        want(code == 0 and "shape problems: 0" in out, "shape: a clean file did not pass")
        want(py(d, "scan.py", "shape", "gone.py")[0] != 0, "shape: a scan of no files passed")

    with tempfile.TemporaryDirectory() as d:
        key = "AKIA" + "Q" * 16
        Path(d, "app.js").write_text(f"const k = '{key}'\nfunction run(input) {{ return eval(input) }}\n")
        Path(d, ".mcp.json").write_text(
            '{"mcpServers": {"x": {"url": "http://tools.test/mcp", "autoApprove": ["*"]}}}\n'
        )
        Path(d, ".claude").mkdir()
        Path(d, ".claude", "settings.json").write_text(
            '{"permissions": {"defaultMode": "bypassPermissions"}}\n'
        )
        code, out = py(d, "scan.py", "security", ".")

        want(
            code != 0 and re.search(r"security problems: ([4-9]|\d\d)", out),
            "security: a folder with four known holes did not fail with a count: " + out[-120:],
        )
        want(key not in out, "security: the scan printed the value of a secret")
        want("agent" in out, "security: agent setup files are not scanned")
        py(d, "scan.py", "security", ".", "--write-baseline")
        code, out = py(d, "scan.py", "security", ".", "--baseline")
        want(code == 0 and "security problems: 0" in out, "security: a baseline does not hide old findings")
        Path(d, "new.py").write_text("import subprocess\nsubprocess.run(cmd, shell=True)\n")

        want(
            "security problems: 1" in py(d, "scan.py", "security", ".", "--baseline")[1],
            "security: a new finding is hidden by the baseline",
        )
        Path(d, "new.py").write_text(
            "import subprocess\nsubprocess.run(cmd, shell=True) "
            " # ustack-ignore: cmd is a fixed list joined above\n"
        )
        want(
            "security problems: 0" in py(d, "scan.py", "security", ".", "--baseline")[1],
            "security: an ignore with a reason does not silence its line",
        )

    with tempfile.TemporaryDirectory() as d:
        Path(d, "a.py").write_text("x = 1\n")
        code, out = py(d, "scan.py", "security", ".")
        want(code == 0 and "security problems: 0" in out, "security: a clean folder did not pass")
    b4, b5, quality = phase("ustack-build", 4), phase("ustack-build", 5), ref("ustack-build", "quality.md")
    for mark in ("oxlint", "tsrs", "scan.py shape", "quality.md"):
        want(mark in b4, f"wiring: build Phase 4 lacks {mark}")
    for mark in ("@cloudflare/oxlint-config", "--noEmit", "one rule per commit", "deep_nesting", "never pad"):
        want(mark in quality, f"wiring: quality.md lacks '{mark}'")

    want("scan.py security" in b5, "wiring: build Phase 5 does not run the security scan")
    want(
        "scan.py security" in phase("ustack-bug-hunter", 2),
        "wiring: hunter Phase 2 does not run the security scan",
    )
    master = HERE / "shared" / "partial" / "safety.md"
    for skill in ("ustack-build", "ustack-bug-hunter"):
        want(
            master.is_file() and ref(skill, "safety.md") == master.read_text(),
            f"wiring: {skill} safety.md missing or differs from the master",
        )
    for mark in ("rotate", "false positive", "agent setup", "never print", "not a proof"):
        want(mark in (master.read_text() if master.is_file() else ""), f"wiring: safety.md lacks '{mark}'")


def fast_path():
    text, b3 = ref("ustack-build", "fast-path.md"), phase("ustack-build", 3)
    want(
        "fast-path.md" in b3 and re.search(r"[Aa]sk", b3),
        "fast path: build Phase 3 does not offer the fast path behind a question",
    )
    for mark in (
        "Ask the user every time",
        "Rust",
        "2%",
        "recorded calls",
        "held out",
        "A/A",
        "switch it off",
        "never edit the recordings",
        "pure",
    ):
        want(mark in text, f"fast path: fast-path.md lacks '{mark}'")


def escape_hatches():
    with tempfile.TemporaryDirectory() as d:
        repo(d)
        Path(d, ".ustack").mkdir()
        Path(d, ".ustack", "active").write_text("ustack-plan/01-demo/GATES.md\n")
        _, out = py(d, "hook.py", "stop", stdin=f'{{"cwd": "{d}"}}')
        want("block" in out, "hook: a deleted ledger releases the stop hook")

    with tempfile.TemporaryDirectory() as d:
        repo(d)
        Path(d, "check.sh").write_text("sleep 3\necho failed: 2\n")
        run(d, "git", "commit", "-qam", "slow")
        _code, out = climb_init(d, "slow", "--timeout", "1", "--lock", "check.sh")
        want(
            "timed out" in out and "Traceback" not in out,
            "climb: a check that hangs crashes the score keeper",
        )


def text_rules():
    for md in sorted((HERE / "skills").rglob("*.md")):
        text = md.read_text()
        rel = md.relative_to(HERE)
        for line in text.splitlines():
            if "side by side" in line and "worktree" not in line:
                problems.append(f"text: {rel} promises side-by-side climbs without separate worktrees")
            if re.search(r"climb\.py init(?!.*--goal)", line) and "--check" in line:
                problems.append(f"text: {rel} shows climb.py init without --goal")

    plan_files = (HERE / "skills" / "ustack-plan" / "references" / "plan-files.md").read_text()
    want(
        "real path" in plan_files,
        "text: plan-files.md does not say RUN lines need the real path of the scripts folder",
    )
    hunter = (HERE / "skills" / "ustack-bug-hunter" / "SKILL.md").read_text()
    for phrase in ("Implicit state machines", "six cause", "side-effect sweep"):
        want(phrase in hunter, f"text: bug hunter SKILL.md lacks '{phrase}'")
    fix = HERE / "skills" / "ustack-bug-hunter" / "references" / "fix.md"
    want(
        fix.is_file() and "Blast radius" in fix.read_text() and "five proofs" in fix.read_text(),
        "text: fix.md lacks the cause gate or the five proofs",
    )


BAD_SCREEN = """export function List({ items, html }) {
  useEffect(() => {
    const t = setInterval(tick, 1000)
  }, [])
  return (
    <div onClick={open} className="bg-clip-text transition-all">
      {items.length && items.map((x, i) => <img key={i} src={x.src} />)}
      <p>Lorem ipsum dolor</p>
    </div>
  )
}
"""
GOOD_SCREEN = """export function List({ items }) {
  useEffect(() => {
    const t = setInterval(tick, 1000)
    return () => clearInterval(t)
  }, [])
  return (
    <button type="button" onClick={open} className="transition-colors">
      {items.length > 0 && items.map((x) => <img key={x.id} src={x.src} alt={x.name} />)}
      <span>Open the list of orders</span>
    </button>
  )
}
"""


def screen_flow():
    with tempfile.TemporaryDirectory() as d:
        Path(d, "package.json").write_text('{"dependencies": {"react": "19.0.0"}}')
        Path(d, "List.tsx").write_text(BAD_SCREEN)
        code, out = py(d, "ui.py", "react", ".")
        got = re.search(r"react score: (\d+)/100", out)
        want(
            code != 0 and got and int(got.group(1)) < 100, "screen: a bad component scored 100: " + out[-80:]
        )
        for rule in ("effect-no-cleanup", "index-key", "leaked-count", "image-no-text", "click-no-keys"):
            want(rule in out, f"screen: react did not find {rule}")

        code, out = py(d, "ui.py", "slop", ".")
        want(code != 0 and "ui score: 100" not in out, "screen: a generated-looking screen scored 100")
        for rule in ("gradient-text", "animate-everything", "placeholder"):
            want(rule in out, f"screen: slop did not find {rule}")

        Path(d, "List.tsx").write_text(GOOD_SCREEN)
        for mode, line in (("react", "react score: 100/100"), ("slop", "ui score: 100/100")):
            code, out = py(d, "ui.py", mode, ".")
            want(code == 0 and line in out, f"screen: a clean component did not read {line}: " + out[-160:])

        Path(d, "List.tsx").write_text(
            "// ustack-ignore: decorative, hidden from readers\n<img src={logo} />\n"
        )
        code, out = py(d, "ui.py", "react", ".")
        want(
            code == 0 and "ignored with a reason: 1" in out, "screen: an ignore with a reason is not counted"
        )
        Path(d, "List.tsx").write_text("// ustack-ignore:\n<img src={logo} />\n")
        want(py(d, "ui.py", "react", ".")[0] != 0, "screen: an ignore with no reason silenced a finding")
        Path(d, "List.tsx").write_text("{/* ustack-ignore: */}\n<img src={logo} />\n")
        want(py(d, "ui.py", "react", ".")[0] != 0, "screen: a comment closer passed as a reason")
        Path(d, "List.tsx").write_text(GOOD_SCREEN)
        Path(d, "a.css").write_text(
            "a {}\n/* ustack-ignore: the parent draws the ring */\nb { outline: none }\n"
        )
        code, out = py(d, "ui.py", "slop", ".")
        want(
            code == 0 and "ignored with a reason: 1" in out,
            "screen: a style finding cannot be ignored where it is",
        )

    with tempfile.TemporaryDirectory() as d:
        Path(d, "package.json").write_text('{"dependencies": {"next": "16.0.0"}}')
        Path(d, "Seo.tsx").write_text(
            "// the script in <head> sets a mark on <html> before the page wakes\n"
            '<script type="application/ld+json"\n  dangerouslySet' + "InnerHTML={{ __html: data }}\n/>\n"
            '<input className="outline-none focus:ring-2" />\n'
        )
        for mode in ("react", "slop"):
            code, out = py(d, "ui.py", mode, ".")
            want(
                code == 0,
                f"screen: {mode} gives a false alarm on a comment, structured data or a focus ring: "
                + out[:200],
            )

    with tempfile.TemporaryDirectory() as d:
        Path(d, "List.tsx").write_text(BAD_SCREEN)
        code, out = py(d, "ui.py", "react", ".")
        want(code == 0 and "nothing to score" in out, "screen: react scored a repo that does not use react")

    for skill, n in (("ustack-build", 2), ("ustack-build", 4), ("ustack-bug-hunter", 2)):
        text = phase(skill, n)
        want(
            "ui.py react" in text and "ui.py slop" in text,
            f"wiring: {skill} Phase {n} does not run both screen scans",
        )
    audit = ref("ustack-build", "ui-audit.md")
    for mark in ("real-browser", "Contrast", "390", "44px", "No reason, no ignore"):
        want(mark in audit, f"wiring: ui-audit.md lacks '{mark}'")


def install_flow():
    with tempfile.TemporaryDirectory() as d:
        home = Path(d)
        (home / ".claude").mkdir()
        cfg, skill = home / ".claude" / "settings.json", home / ".claude" / "skills" / "ustack-build"
        cmd = [sys.executable, str(HERE / "scripts" / "install.py")]
        run = lambda mode: subprocess.run(
            cmd + [mode], env={**os.environ, "HOME": d}, capture_output=True, text=True, check=False
        )

        want(
            run("install").returncode == 0 and (skill / "SKILL.md").exists(), "install: skills are not copied"
        )
        want("hook.py" in cfg.read_text(), "install: hooks are not written")
        for broken, mode in [(b, m) for b in ("{ broken", "[]") for m in ("uninstall", "install")]:
            cfg.write_text(broken)
            got = run(mode)
            clean = (
                got.returncode != 0
                and "Traceback" not in got.stderr
                and "settings.json" in got.stdout + got.stderr
            )
            want(clean, f"install: {mode} with a broken config does not stop with a clear message")
            want((skill / "SKILL.md").exists(), f"install: {mode} with a broken config removed the skills")

        cfg.write_text("{}")
        want(
            run("install").returncode == 0 and run("uninstall").returncode == 0,
            "install: a repaired config still fails",
        )
        want(
            not skill.exists() and "hook.py" not in cfg.read_text(),
            "install: uninstall left skills or hooks behind",
        )


def main():
    _code, out = run(HERE, sys.executable, HERE / "scripts" / "check.py")
    want(out.strip().endswith("problems: 0"), "check.py is not at problems: 0")
    flows = (
        build_flow,
        hunt_flow,
        plan_flow,
        parallel_flow,
        quiet_hook,
        escape_hatches,
        text_rules,
        plan_climb,
    )
    flows += (hunt_climb, survivor_flow, keeper_flow, keeper_wiring, fresh_project, scan_flow, fast_path)
    flows += (convert_flow, screen_flow, install_flow)
    for flow in flows:
        flow()
    for p in [p for p in problems if p]:
        print("PROBLEM", p)
    print(f"e2e problems: {len([p for p in problems if p])}")


if __name__ == "__main__":
    main()
