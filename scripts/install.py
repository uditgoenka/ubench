#!/usr/bin/env python3
"""Install or remove the four ubench skills and their always-on hooks.

usage: install.py [install|uninstall]
Skills go to ~/.claude/skills and ~/.codex/skills. Hook entries are merged into
~/.claude/settings.json and ~/.codex/hooks.json. Each file is backed up first.
"""

import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SKILLS = ["ubench-plan", "ubench-build", "ubench-bug-hunter", "ubench-convert", "ubench-security-audit"]
MARK = "ubench-build/scripts/hook.py"
HOME = Path.home()
TARGETS = [
    (HOME / ".claude" / "skills", HOME / ".claude" / "settings.json"),
    (HOME / ".codex" / "skills", HOME / ".codex" / "hooks.json"),
]


def entries(skills_dir):
    hook = f'python3 "{skills_dir / "ubench-build" / "scripts" / "hook.py"}"'
    return {
        "Stop": {"hooks": [{"type": "command", "command": hook + " stop", "timeout": 20}]},
        "PreToolUse": {
            "matcher": "Edit|Write|MultiEdit|apply_patch",
            "hooks": [{"type": "command", "command": hook + " pretool", "timeout": 10}],
        },
    }


def ours(group):
    return any(MARK in h.get("command", "") for h in group.get("hooks", []))


def load(cfg_path):
    try:
        data = json.loads(cfg_path.read_text()) if cfg_path.exists() else {}
    except ValueError:
        data = None
    if not isinstance(data, dict):
        sys.exit(f"{cfg_path} is not a valid JSON object. Fix it and run again. Nothing was changed.")
    return data


def merge(cfg_path, skills_dir, add, data):
    if cfg_path.exists():
        shutil.copy2(cfg_path, cfg_path.with_name(cfg_path.name + f".ubench-bak-{int(time.time())}"))
    hooks = data.setdefault("hooks", {})
    for event, entry in entries(skills_dir).items():
        kept = [g for g in hooks.get(event, []) if not ours(g)]
        hooks[event] = kept + [entry] if add else kept
        if not hooks[event]:
            del hooks[event]
    if not hooks:
        del data["hooks"]
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    cfg_path.write_text(json.dumps(data, indent=2) + "\n")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "install"
    if mode not in ("install", "uninstall"):
        sys.exit(__doc__)
    found = [t for t in TARGETS if t[0].parent.exists()]
    for skills_dir, _ in set(TARGETS) - set(found):
        print(f"skip {skills_dir.parent} (not found)")
    configs = [load(cfg_path) for _, cfg_path in found]  # every config is read before anything changes

    for (skills_dir, cfg_path), data in zip(found, configs):
        if mode == "uninstall":
            merge(cfg_path, skills_dir, False, data)  # hooks go first, so none points at a removed script
        for name in SKILLS:
            dest = skills_dir / name
            if dest.is_symlink():
                dest.unlink()  # a link made by another installer: remove the link, never its target
            elif dest.exists():
                print(
                    f"warning: replacing existing {dest} - any local edits inside it are lost. "
                    "Skills are plain copies; keep your changes elsewhere."
                )
                shutil.rmtree(dest)
            if mode == "install":
                shutil.copytree(HERE / "skills" / name, dest, ignore=shutil.ignore_patterns("__pycache__"))
        if mode == "install":
            merge(cfg_path, skills_dir, True, data)
        print(f"{mode} ok: {skills_dir}")


if __name__ == "__main__":
    main()
