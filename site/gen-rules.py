"""Writes app/data/rules.json: every rule the scanners can print, with the scanner's own words."""

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("check_home", HERE / "check-home.py")
assert spec and spec.loader, "check-home.py did not load"
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

GROUPS = {
    "security": "code secret",
    "agent": "agent",
    "config": "config",
    "a11y": "a11y",
    "look": "fit look motion theme type words",
    "react": "legacy render safety size speed state",
}
FAMILY = {prefix: family for family, prefixes in GROUPS.items() for prefix in prefixes.split()}

# Rules whose words live in scanner code, not in a rule table. N stands for a number the scanner fills in.
IN_CODE = {
    "a11y/click-no-keys": ("high", "a click on a plain box: use a button, or add a role and key handling"),
    "a11y/frame-no-title": ("medium", "a frame with no title"),
    "a11y/image-no-text": ("high", "an image with no alt text"),
    "a11y/link-no-target": ("medium", "a link with no href: use a button"),
    "a11y/page-no-language": ("medium", "the page does not name its language"),
    "agent/unpinned-server": ("medium", "agent setup runs a tool server with no pinned version"),
    "look/glass-everywhere": ("low", "blur on four or more surfaces in one file"),
    "motion/no-calm-mode": ("medium", "motion with no reduced-motion rule anywhere"),
    "safety/new-tab-opener": ("medium", "a new tab with no rel: add noopener"),
    "secret/env-committed": ("high", "an env file is committed"),
    "state/effect-no-cleanup": ("high", "the effect starts something and never stops it"),
    "comment_echo": ("", "commented-out code: delete it, git keeps the old version"),
    "cramped_layout": ("", "N+ lines with no blank line: group the steps"),
    "deep_nesting": ("", "N levels deep: return early or move the inner part to a helper"),
    "dense_line": ("", "one line does too much: split it"),
    "duplicate_block": ("", "same steps as an earlier block: share one helper"),
    "repetitive_structure": ("", "N branches test one name against a value: use a lookup table"),
}


def words():
    said = dict(IN_CODE)
    said |= {row[1]: (row[2], row[5]) for row in check.ui.LINE_ROWS}
    said |= {row[0]: (row[1], row[3]) for row in check.ui.TEXT_ROWS}
    return said | {f"{g}/{r}": (level, text) for g, r, level, _, _, text in check.scan.RULES}


def row(rule, level, says):
    family = FAMILY[rule.split("/")[0]] if "/" in rule else "shape"
    return {"id": rule, "family": family, "level": level, "says": says}


def main():
    said, real = words(), sorted(check.real_rules())
    lost = [r for r in real if r not in said]
    assert not lost, f"no words for: {lost}"

    rows = [row(r, *said[r]) for r in real]
    (HERE / "app/data/rules.json").write_text(json.dumps(rows, indent=2) + "\n")
    print(f"rules written: {len(rows)}")


if __name__ == "__main__":
    main()
