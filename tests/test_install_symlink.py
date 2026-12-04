"""The installer must work when a skill folder is a link made by another installer."""

import os
import subprocess
import sys
from pathlib import Path

INSTALL = Path(__file__).resolve().parent.parent / "scripts" / "install.py"


def linked_home(tmp_path):
    store = tmp_path / "store" / "ubench-plan"
    store.mkdir(parents=True)
    (store / "marker").write_text("kept")
    skills = tmp_path / ".claude" / "skills"
    skills.mkdir(parents=True)
    (skills / "ubench-plan").symlink_to(store, target_is_directory=True)
    return store, skills / "ubench-plan"


def run(tmp_path, mode):
    env = {**os.environ, "HOME": str(tmp_path)}
    return subprocess.run(
        [sys.executable, str(INSTALL), mode], capture_output=True, text=True, env=env, check=False
    )


def test_install_replaces_a_linked_skill_folder_and_keeps_the_link_target(tmp_path):
    store, dest = linked_home(tmp_path)
    done = run(tmp_path, "install")
    assert done.returncode == 0, done.stderr
    assert not dest.is_symlink()
    assert (dest / "SKILL.md").exists()
    assert (store / "marker").read_text() == "kept"


def test_uninstall_removes_a_linked_skill_folder_and_keeps_the_link_target(tmp_path):
    store, dest = linked_home(tmp_path)
    done = run(tmp_path, "uninstall")
    assert done.returncode == 0, done.stderr
    assert not dest.is_symlink() and not dest.exists()
    assert (store / "marker").read_text() == "kept"
