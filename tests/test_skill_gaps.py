"""Checks for holes a real plan run found in the scripts. Each test drives a script
the way a user does: by its command line, in a temp folder.
Run: uvx --with pytest pytest tests/test_skill_gaps.py -q"""

import json
import os
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "shared" / "scripts"
ENV = dict(
    os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t"
)

MACHINES = """## Machine: Order
start: draft
end: paid
stored: none yet
| from | event | guard | to |
|---|---|---|---|
| draft | pay | amount matches | paid |

## Machine: Parcel
start: packed
end: sent
stored: none yet
| from | event | guard | to |
|---|---|---|---|
| packed | send | inferred: no filter on the state before | sent |
"""
STORY = """S1. As a buyer, I want to pay, so that the order ships.
    Accept: the order reads paid
    Machine: Order (pay), Parcel (send)      Gate: G1
"""
PLAN = {
    "01-brief.md": "# Brief\n",
    "02-decisions.md": "D1. Pay by card.\nStatus: decided\n",
    "03-glossary.md": "# Words\n",
    "04-architecture.md": "## Layers\n| layer | path | may use |\n|---|---|---|\n| core | src/core | nothing |\n",
    "05-state-machines.md": MACHINES,
    "06-user-stories.md": STORY,
    "08-solution.md": "# Solution\n",
    "09-test-plan.md": "# Tests\n",
    "GATES.md": "# Gates\n- [ ] G1: tests pass\n  RUN: test -d . && echo passed 3\n  WANT: ^passed 3$\n",
    "Tasks.md": "| id | phase | task | status | proof |\n|---|---|---|---|---|\n| T01 | build | pay, story S1 | todo |  |\n",
}


def script(name, *args, cwd=None):
    run = subprocess.run(
        [sys.executable, str(SCRIPTS / name), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        env=ENV,
        check=False,
    )
    return run.returncode, run.stdout + run.stderr


def plan_score(folder, **changed):
    for name, text in {**PLAN, **changed}.items():
        Path(folder, name).write_text(text)
    return script("gates.py", "plan", str(folder))


def test_whole_plan_reads_zero(tmp_path):
    code, out = plan_score(tmp_path)
    assert code == 0 and "plan problems: 0" in out, out


def test_machine_in_no_story_is_a_plan_problem(tmp_path):
    code, out = plan_score(tmp_path, **{"06-user-stories.md": STORY.replace(", Parcel (send)", "")})
    assert code == 1 and "plan problems: 1" in out and "Parcel" in out, out


def test_story_with_no_gate_is_a_plan_problem(tmp_path):
    code, out = plan_score(tmp_path, **{"06-user-stories.md": STORY.replace("Gate: G1", "")})
    assert code == 1 and "plan problems: 1" in out and "S1" in out, out


def test_open_decision_with_no_owner_is_a_plan_problem(tmp_path):
    code, out = plan_score(tmp_path, **{"02-decisions.md": "D1. Pay by card.\nStatus: open\n"})
    assert code == 1 and "plan problems: 1" in out and "owner" in out, out
    code, out = plan_score(
        tmp_path, **{"02-decisions.md": "D1. Pay by card.\nStatus: open (owner: the user)\n"}
    )
    assert code == 0, out


def test_machine_check_counts_rows_nobody_read_from_code(tmp_path):
    Path(tmp_path, "m.md").write_text(MACHINES)
    code, out = script("machine.py", "check", str(tmp_path / "m.md"))
    assert code == 0 and "machine problems: 0" in out, out
    assert "inferred rows: 1 of 2" in out, out


def test_tracker_set_says_what_it_changed(tmp_path):
    tasks = tmp_path / "Tasks.md"
    tasks.write_text(PLAN["Tasks.md"])
    code, out = script("tracker.py", "set", str(tasks), "T01", "done", "npm test: 3 passed")
    assert code == 0 and "T01" in out and "done" in out, out


def test_an_equal_score_names_the_fix_flag(tmp_path):
    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, capture_output=True, env=ENV, check=True)

    Path(tmp_path, "check.sh").write_text("echo problems: $(cat n.txt)\n")
    Path(tmp_path, "n.txt").write_text("2\n")
    git("init", "-q", ".")
    git("add", "-A")
    git("commit", "-q", "-m", "base")
    code, out = script(
        "climb.py",
        "init",
        "t",
        "--goal",
        "g",
        "--check",
        "sh check.sh",
        "--score",
        r"problems: (\d+)",
        "--target",
        "0",
        "--lock",
        "check.sh",
        cwd=tmp_path,
    )
    assert code == 0, out
    Path(tmp_path, "notes.txt").write_text("work that does not move the score\n")
    code, out = script("climb.py", "try", "t", "tidy", cwd=tmp_path)
    assert "UNDONE" in out and "--fix" in out, out


def test_tracker_status_shows_the_note_of_a_task_in_progress(tmp_path):
    tasks = tmp_path / "Tasks.md"
    tasks.write_text(PLAN["Tasks.md"])
    code, out = script("tracker.py", "set", str(tasks), "T01", "doing", "slice 3 of 7")
    assert code == 0, out
    _, out = script("tracker.py", "status", str(tasks))
    assert "slice 3 of 7" in out, out


def test_relock_can_replace_a_wrong_check_command(tmp_path):
    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, capture_output=True, env=ENV, check=True)

    Path(tmp_path, "check.sh").write_text("echo problems: 2\n")
    git("init", "-q", ".")
    git("add", "-A")
    git("commit", "-q", "-m", "base")
    start = ["climb.py", "init", "t", "--goal", "g", "--check", "sh check.sh", "--lock", "check.sh"]
    code, out = script(*start, "--score", r"problems: (\d+)", cwd=tmp_path)
    assert code == 0, out
    Path(tmp_path, "sum.sh").write_text("echo total: 5\n")
    change = ["--check", "sh sum.sh", "--score", r"total: (\d+)", "--lock", "sum.sh"]
    code, out = script(
        "climb.py", "relock", "t", "--why", "the check read one count of two", *change, cwd=tmp_path
    )
    assert code == 0 and "Score is now 5" in out, out
    code, out = script("climb.py", "status", "t", cwd=tmp_path)
    assert "sh sum.sh" in out, out


TWO_TASKS = PLAN["Tasks.md"] + "| T02 | build | ship | done | npm test: 3 passed |\n"


def test_tracker_progress_prints_a_bar(tmp_path):
    tasks = tmp_path / "Tasks.md"
    tasks.write_text(TWO_TASKS)
    code, out = script("tracker.py", "progress", str(tasks))
    assert code == 1 and "progress: [##########----------] 1/2 50%" in out, out


def test_stop_hook_shows_the_progress_bar(tmp_path):
    plan = tmp_path / "plan"
    Path(tmp_path, ".ubench").mkdir()
    plan.mkdir()
    Path(tmp_path, ".ubench", "active").write_text("plan/GATES.md\n")
    Path(plan, "GATES.md").write_text(PLAN["GATES.md"])
    Path(plan, "Tasks.md").write_text(TWO_TASKS)
    run = subprocess.run(
        [sys.executable, str(SCRIPTS / "hook.py"), "stop"],
        input=json.dumps({"cwd": str(tmp_path)}),
        capture_output=True,
        text=True,
        check=False,
    )
    assert "1/2 50%" in run.stdout, run.stdout + run.stderr


def test_stop_hook_still_blocks_when_the_tracker_cannot_be_read(tmp_path):
    plan = tmp_path / "plan"
    Path(tmp_path, ".ubench").mkdir()
    plan.mkdir()
    Path(tmp_path, ".ubench", "active").write_text("plan/GATES.md\n")
    Path(plan, "GATES.md").write_text(PLAN["GATES.md"])
    Path(plan, "Tasks.md").write_bytes(b"\xff\xfe not text")
    run = subprocess.run(
        [sys.executable, str(SCRIPTS / "hook.py"), "stop"],
        input=json.dumps({"cwd": str(tmp_path)}),
        capture_output=True,
        text=True,
        check=False,
    )
    assert '"decision": "block"' in run.stdout, run.stdout + run.stderr
