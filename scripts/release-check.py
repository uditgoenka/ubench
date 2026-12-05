#!/usr/bin/env python3
"""Release readiness for 0.1.05. Prints 'release problems: N'.

Red on purpose until every surface says 0.1.05 and the fixed contracts hold:
- VERSION and all three plugin manifests at 0.1.05, README badge + install line too
- the consent gate never opens without an answer (regression from the 0.1.04 bug)
- security-check.sh scores a missing or broken scanner as a problem, never clean
- the consent disclosure names UBENCH_AUDIT_MODEL, not one fixed vendor
"""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = "0.1.05"
problems = []


def bad(msg):
    problems.append(msg)
    print("PROBLEM", msg)


# 1. every version surface
for path, pattern in [
    (ROOT / "VERSION", None),
    (ROOT / ".claude-plugin" / "plugin.json", '"version": "([^"]+)"'),
    (ROOT / ".claude-plugin" / "marketplace.json", None),
    (ROOT / ".codex-plugin" / "plugin.json", '"version": "([^"]+)"'),
]:
    if not path.exists():
        bad(f"{path.name} missing")
        continue
    text = path.read_text()
    if path.name == "VERSION" and text.strip() != VERSION:
        bad(f"VERSION at {text.strip()}, want {VERSION}")
    if path.name == ".claude-plugin/marketplace.json" and VERSION not in text:
        bad(f"{path.name} lacks {VERSION}")
    if pattern:
        m = re.search(pattern, text)
        if not m or m.group(1) != VERSION:
            bad(f"{path.name} version not {VERSION}")

readme = (ROOT / "README.md").read_text()
if f"version-{VERSION}-orange" not in readme:
    bad("README badge not at " + VERSION)
if f"Version `{VERSION}`" not in readme:
    bad("README install line not at " + VERSION)
if "## What is new in 0.1.05" not in readme:
    bad("README has no 0.1.05 notes")

# 2. consent gate contract: three ignored asks never open the gate
consent = ROOT / "skills" / "ubench-security-audit" / "scripts" / "consent.py"


def consent_limit_runs():
    """Runs needed to pass the ask limit: parse LIMIT from consent.py."""
    m = re.search(r"^LIMIT = (\d+)", consent.read_text(), re.MULTILINE)
    return int(m.group(1)) if m else 3


r = subprocess.run([sys.executable, str(consent), "--self-test"], capture_output=True, text=True, check=False)
if "self-test ok" not in r.stdout:
    bad("consent self-test failed: " + (r.stderr.strip()[-120:] or r.stdout.strip()[-120:]))

with tempfile.TemporaryDirectory() as d:
    run = str(Path(d) / "run")
    outs = [
        subprocess.run(
            [sys.executable, str(consent), "check", run], capture_output=True, text=True, check=False
        ).stdout.strip()
        for _ in range(consent_limit_runs() + 1)
    ]
    if any(not o for o in outs[:3]):
        bad("consent ask vanished before any answer")
    if not outs[-1]:
        bad("after the limit the gate fell silent with no answer recorded")

# 3. security-check.sh: missing or broken scanner must count as a problem
script = ROOT / "scripts" / "security-check.sh"
tmp = Path(tempfile.mkdtemp())
fake = tmp / "semgrep"
fake.write_text("#!/bin/sh\nfalse\n")
fake.chmod(0o755)
env_dir = str(tmp)
r = subprocess.run(
    ["sh", str(script)], capture_output=True, text=True, env={"PATH": env_dir + ":/usr/bin:/bin"}, check=False
)
m = re.search(r"security problems: (\d+)", r.stdout)
if not m or int(m.group(1)) < 1:
    bad("broken semgrep scored clean")

# 4. vendor mandate gone
skill = (ROOT / "skills" / "ubench-security-audit" / "SKILL.md").read_text()
cscript = consent.read_text()
cref = (ROOT / "skills" / "ubench-security-audit" / "references" / "consent.md").read_text()
if "60db.ai/token-factory" in skill or "60db.ai/token-factory" in cscript or "60db.ai/token-factory" in cref:
    bad("vendor mandate still present in the skill")
if "UBENCH_AUDIT_MODEL" not in cscript or "UBENCH_AUDIT_MODEL" not in skill:
    bad("UBENCH_AUDIT_MODEL override missing")


def consent_limit_runs():
    """Runs needed to pass the ask limit: parse LIMIT from consent.py."""
    m = re.search(r"^LIMIT = (\d+)", consent.read_text(), re.MULTILINE)
    return int(m.group(1)) if m else 3


print(f"release problems: {len(problems)}")
sys.exit(0)
