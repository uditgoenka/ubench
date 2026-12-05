#!/usr/bin/env python3
"""Done-checker. Reads a GATES.md ledger. A gate is met only when its command
exits 0, its output matches WANT, and the proof belongs to the current wording."""

import csv
import hashlib
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

GATE = re.compile(r"^- \[( |x)\] (G\d+): (.+)$")
EVIDENCE = re.compile(r"[\w./-]+\.\w+:\d+")
WEAK = re.compile(r"^\s*(true|:|echo\b[^|;&]*|exit 0)\s*$")


def parse(path):
    gates, drops, errors, cur = [], {}, [], None
    for n, line in enumerate(Path(path).read_text().splitlines(), 1):
        m = GATE.match(line)
        if m:
            cur = {"id": m.group(2), "title": m.group(3), "line": n}
            gates.append(cur)
        elif line.startswith("DROP: "):
            parts = line[6:].split(None, 1)
            if len(parts) < 2 or not parts[1].strip():
                errors.append(f"line {n}: DROP needs a gate id and a reason")
            else:
                drops[parts[0]] = parts[1]
        elif cur and re.match(r"^  (RUN|WANT|MANUAL|PROOF): ", line):
            k, v = line.strip().split(": ", 1)
            cur[k] = v
        elif line.startswith("- [") and not m:
            errors.append(f"line {n}: gate line is malformed")

    ids = [g["id"] for g in gates]
    if not gates:
        errors.append("no gates: an empty ledger is not done")
    errors += [f"duplicate gate id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    errors += [f"DROP names unknown gate {i}" for i in drops if i not in ids]
    for g in gates:
        if "RUN" in g and "WANT" not in g:
            errors.append(f"{g['id']}: RUN without WANT")
        if "RUN" not in g and "MANUAL" not in g:
            errors.append(f"{g['id']}: needs RUN + WANT, or MANUAL with written proof")
    return gates, drops, errors


def digest(g):
    fields = (g["title"], g.get("RUN", ""), g.get("WANT", ""))
    return hashlib.sha256(repr(fields).encode()).hexdigest()[:12]


def met(g):
    if "RUN" not in g:
        return bool(g.get("MANUAL", "").strip()) and not g["MANUAL"].startswith("(")
    return g.get("PROOF", "").startswith(digest(g) + " ")


def lint(gates):
    out = []
    for g in gates:
        if "RUN" not in g:
            continue
        if WEAK.match(g["RUN"]):
            out.append(f"{g['id']}: RUN cannot fail ({g['RUN']})")
        try:
            if re.search(g["WANT"], ""):
                out.append(f"{g['id']}: WANT matches empty output, so it proves nothing")
        except re.error as e:
            out.append(f"{g['id']}: WANT is not a valid regex ({e})")

        if (
            re.search(r"grep -v|(?:^|\s)!\s|not found|no matches", g["RUN"])
            and "CONTROL" not in g["title"].upper()
        ):
            out.append(
                f"{g['id']}: checks for absence. Add a control gate that shows the probe can find the thing"
            )
    return out


def write_proof(path, g, proof):
    lines = Path(path).read_text().splitlines()
    i = g["line"] - 1
    lines[i] = re.sub(r"^- \[.\]", "- [x]" if proof else "- [ ]", lines[i])
    j = i + 1
    while j < len(lines) and lines[j].startswith("  "):
        if lines[j].startswith("  PROOF: "):
            del lines[j]
            continue
        j += 1
    if proof:
        lines.insert(j, "  PROOF: " + proof)
    Path(path).write_text("\n".join(lines) + "\n")


def report(path):
    gates, drops, errors = parse(path)
    if errors:
        for e in errors:
            print("ERROR", e)
        return 2
    unmet = [g for g in gates if not met(g) and g["id"] not in drops]
    for g in gates:
        state = "met" if met(g) else "UNMET"
        tag = "DROPPED" if g["id"] in drops else state
        print(f"{tag:8} {g['id']} {g['title']}")
    print(f"gates: {len(gates) - len(unmet) - len(drops)} met, {len(unmet)} unmet, {len(drops)} dropped")
    if drops:
        print("HANDOFF REQUIRED: a dropped gate is never success. Tell the user each one.")
    return 1 if unmet or drops else 0


def workdir(path):
    """Gate commands run from the repo root, so a ledger inside a run folder still works."""
    here = Path(path).resolve().parent
    r = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], cwd=here, capture_output=True, text=True, check=False
    )
    return Path(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else here


def run(path):
    gates, drops, errors = parse(path)
    cwd = workdir(path)
    if errors or lint(gates):
        for e in errors + lint(gates):
            print("ERROR", e)
        return 2

    for g in sorted((g for g in gates if "RUN" in g and g["id"] not in drops), key=lambda g: -g["line"]):
        try:
            r = subprocess.run(
                g["RUN"],
                # nosemgrep: python.lang.security.audit.subprocess-shell-true.subprocess-shell-true
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=1800,
                check=False,
            )  # ubench-ignore: a gate is a shell line the user wrote

            code, out = r.returncode, r.stdout + r.stderr
        except subprocess.TimeoutExpired:
            code, out = 124, "timed out after 1800s"
        ok = code == 0 and re.search(g["WANT"], out)
        proof = (
            f"{digest(g)} {hashlib.sha256(out.encode()).hexdigest()[:12]} {time.strftime('%Y-%m-%dT%H:%M')}"
            if ok
            else ""
        )
        write_proof(path, g, proof)
        if not ok:
            print(f"FAILED {g['id']} exit {code}: {out.strip()[-300:]}")
    return report(path)


PLAN_FILES = [
    "01-brief.md",
    "02-decisions.md",
    "03-glossary.md",
    "04-architecture.md",
    "05-state-machines.md",
    "06-user-stories.md",
    "08-solution.md",
    "09-test-plan.md",
    "GATES.md",
    "Tasks.md",
]


def counted(script, path, label, *extra):
    """The problems another checker counts in one file, as a list of that length."""
    if not path.is_file():
        return []
    cmd = [sys.executable, str(Path(__file__).resolve().parent / script), "check", str(path), *extra]
    m = re.search(label + r": (\d+)", subprocess.run(cmd, capture_output=True, text=True, check=False).stdout)
    text = f"{path.name}: {label} {m.group(1) if m else 'unknown (the checker crashed)'}"
    return [text] * (int(m.group(1)) if m else 1)


def tally(found, what):
    for f in found:
        print("PROBLEM", f)
    print(f"{what} problems: {len(found)}")
    return 1 if found else 0


def plan(folder):
    """The plan score: every missing file, table hole, boundary problem, weak gate and
    story with no task row is one problem. Zero means the plan is whole, not that it is right."""
    d = Path(folder)
    found = [f"{f} is missing" for f in PLAN_FILES if not (d / f).is_file()]
    found += counted("machine.py", d / "05-state-machines.md", "machine problems")
    found += counted("arch.py", d / "04-architecture.md", "boundary problems", "--plan")

    if (d / "GATES.md").is_file():
        gates, _, errors = parse(d / "GATES.md")
        found += [f"GATES.md: {e}" for e in errors + lint(gates)]
    if (d / "06-user-stories.md").is_file():
        rows = (d / "Tasks.md").read_text() if (d / "Tasks.md").is_file() else ""
        stories = re.findall(r"^\s*(S\d+)\b", (d / "06-user-stories.md").read_text(), re.MULTILINE)
        found += [
            f"story {s} has no row in Tasks.md"
            for s in dict.fromkeys(stories)
            if not re.search(rf"\b{s}\b", rows)
        ]
        if not stories:
            found.append("06-user-stories.md has no story with an id like S1")
        text = (d / "06-user-stories.md").read_text()
        for block in re.split(r"(?m)^\s*(?=S\d+\b)", text):
            sid = re.match(r"S\d+", block)
            if sid and not re.search(r"\bGate:\s*G\d+", block):
                found.append(f"story {sid.group()} names no gate")
        if (d / "05-state-machines.md").is_file():
            names = re.findall(r"(?m)^#+\s*Machine:\s*(\w+)", (d / "05-state-machines.md").read_text())
            found += [
                f"machine {n} is in no story (name it there, with its events or as system events only)"
                for n in dict.fromkeys(names)
                if not re.search(rf"\b{n}\b", text)
            ]
    if (d / "02-decisions.md").is_file():
        loose = re.findall(
            r"(?m)^\s*Status:\s*open\b(?!\s*\(owner:\s*\S)", (d / "02-decisions.md").read_text()
        )
        found += ["02-decisions.md: an open item has no owner"] * len(loose)
    return tally(found, "plan")


REDESIGN_FILES = [
    "01-inventory.md",
    "02-core-issues.md",
    "03-patterns.md",
    "04-before-after.md",
    "05-kill-list.md",
    "06-roadmap.md",
]


def redesign(folder):
    """The redesign score: a missing file, a hole in the target table and a core issue
    with no path:line evidence are one problem each."""
    d = Path(folder)
    found = [f"{f} is missing" for f in REDESIGN_FILES if not (d / f).is_file()]
    found += counted("arch.py", d / "04-before-after.md", "boundary problems", "--plan")

    if (d / "02-core-issues.md").is_file():
        rows = re.findall(r"^\|\s*(C\d+)\s*\|(.*)$", (d / "02-core-issues.md").read_text(), re.MULTILINE)
        found += [
            f"core issue {i} has no path:line evidence" for i, rest in rows if not EVIDENCE.search(rest)
        ]
        if not rows:
            found.append("02-core-issues.md has no issue with an id like C1")
    return tally(found, "redesign")


AUDIT_FILES = [
    "00-scope.md",
    "01-attack-surface.md",
    "02-findings.csv",
    "03-executive-summary.md",
    "04-remediation.md",
    "05-re-test.md",
    "tracker.csv",
    "report.pdf",
]


def audit(folder):
    """The audit score: a missing deliverable, a finding row with no reproduction or
    severity, a tracker row with no status and a scope with no in-scope line are one problem."""
    d = Path(folder)
    found = [f"{f} is missing" for f in AUDIT_FILES if not (d / f).is_file()]

    if (d / "00-scope.md").is_file():
        scope = (d / "00-scope.md").read_text()
        if not re.search(r"^- In scope: \S", scope, re.MULTILINE):
            found.append("00-scope.md has no '- In scope:' line")
        if not re.search(r"^- Out of scope: \S", scope, re.MULTILINE):
            found.append("00-scope.md has no '- Out of scope:' line")

    if (d / "02-findings.csv").is_file():
        with (d / "02-findings.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            if not (r.get("reproduction") or "").strip():
                found.append(f"finding {r.get('id') or '?'} has no reproduction")
            if not (r.get("severity") or "").strip():
                found.append(f"finding {r.get('id') or '?'} has no severity")
        if not rows and (d / "02-findings.csv").read_text().strip().lower() != "none":
            found.append("02-findings.csv has no finding row")
    if (d / "tracker.csv").is_file():
        with (d / "tracker.csv").open(newline="") as f:
            for r in csv.DictReader(f):
                r = {(k or "").strip().lower(): (v or "") for k, v in r.items()}
                if not r.get("status", "").strip():
                    found.append(f"tracker test {r.get('test') or '?'} has no status")
    return tally(found, "audit")


def self_test():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d, "GATES.md")
        p.write_text(
            "# Gates\n- [ ] G1: says hi\n  RUN: echo hi && test -d .\n"
            "  WANT: ^hi$\n- [ ] G2: fails\n  RUN: false\n  WANT: x\n"
        )
        assert run(p) == 1 and "- [x] G1" in p.read_text() and "- [ ] G2" in p.read_text()
        p.write_text(p.read_text().replace("WANT: ^hi$", "WANT: ^h.$"))
        g = parse(p)[0][0]

        assert not met(g), "old proof must not cover a changed gate"
        p.write_text("- [x] G1: hand ticked\n  RUN: test -d .\n  WANT: x\n")
        assert report(p) == 1, "a hand tick is not proof"
        p.write_text("# nothing\n")
        assert report(p) == 2
        p.write_text("- [ ] G1: weak\n  RUN: true\n  WANT: .*\n")
        assert len(lint(parse(p)[0])) == 2 and run(p) == 2
        p.write_text("- [ ] G1: gone\n  RUN: false\n  WANT: x\nDROP: G1 not possible here\n")
        assert report(p) == 1
        assert plan(d) == 1, "an empty folder is not a plan"
        assert redesign(d) == 1, "an empty folder is not a redesign"
        for f in REDESIGN_FILES:
            Path(d, f).write_text("| C1 | five writers | no owner | it is everywhere | bugs |\n")
        Path(d, "04-before-after.md").write_text(
            "## Layers\n| layer | path | may use |\n|---|---|---|\n| core | src/core | nothing |\n"
        )
        assert redesign(d) == 1, "a core issue with no path:line is a problem"
        Path(d, "02-core-issues.md").write_text("| C1 | five writers | no owner | src/a.py:8 | bugs |\n")
        assert redesign(d) == 0
        assert audit(d) > 0, "an empty folder is not an audit"
        for f in AUDIT_FILES:
            Path(d, f).write_text("placeholder\n")
        assert audit(d) > 0, "a scope with no in-scope line is a problem"
        Path(d, "00-scope.md").write_text("- In scope: the repo\n- Out of scope: third-party SaaS\n")
        assert audit(d) > 0, "a tracker row with no status is a problem"
        Path(d, "tracker.csv").write_text("Test,Status\nnmap,\n")
        Path(d, "02-findings.csv").write_text(
            "id,severity,reproduction\nF001,high,first send a request then read the log\n"
        )
        assert audit(d) > 0, "a tracker row with no status is a problem"
        Path(d, "tracker.csv").write_text("Test,Status\nnmap,not run\n")
        assert audit(d) == 0
        Path(d, "report.pdf").unlink()
        assert audit(d) > 0, "an audit with no PDF report is not done"
        Path(d, "report.pdf").write_text("%PDF-placeholder\n")
        assert audit(d) == 0
    print("self-test ok")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    elif len(sys.argv) == 3 and sys.argv[1] in ("lint", "run", "status"):
        if sys.argv[1] == "lint":
            gs, _, errs = parse(sys.argv[2])
            found = errs + lint(gs)
            print("\n".join(found) or "lint ok")
            sys.exit(2 if found else 0)
        sys.exit(run(sys.argv[2]) if sys.argv[1] == "run" else report(sys.argv[2]))
    elif len(sys.argv) == 3 and sys.argv[1] in ("plan", "redesign", "audit"):
        fn = {"plan": plan, "redesign": redesign, "audit": audit}[sys.argv[1]]
        sys.exit(fn(sys.argv[2]))
    else:
        sys.exit("usage: gates.py lint|run|status GATES.md | gates.py plan|redesign|audit FOLDER")
