#!/usr/bin/env python3
"""Repo check. Prints one line per problem, then 'problems: N' as the last line.
Exit code is non-zero only when the check itself cannot run."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ["ubench-plan", "ubench-build", "ubench-bug-hunter", "ubench-convert", "ubench-security-audit"]
SHARED_SCRIPTS = [
    "climb.py",
    "star.py",
    "gates.py",
    "tracker.py",
    "machine.py",
    "arch.py",
    "hook.py",
    "scan.py",
    "ui.py",
]
SHARED_REFS = [
    "state-machines.md",
    "formal-checks.md",
    "deep-thinking.md",
    "field-lessons.md",
    "architecture.md",
    "score-keeper.md",
]
PARTIAL = {
    "safety.md": ["ubench-build", "ubench-bug-hunter", "ubench-security-audit"],
    "ui-audit.md": ["ubench-build", "ubench-bug-hunter"],
}  # shared by some skills only
MAX_LINES, MAX_BYTES, MAX_REF_LINES = 100, 6500, 160
problems = []


def bad(msg):
    problems.append(msg)
    print("PROBLEM", msg)


def front(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if re.match(r"^[a-zA-Z_-]+:", line):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def links(text):
    return [l for l in re.findall(r"\]\(([^)#\s]+)", text) if not re.match(r"[a-z]+://|mailto:", l)]


def check_skill(name):
    d = ROOT / "skills" / name
    md = d / "SKILL.md"
    if not md.is_file():
        return bad(f"{name}: SKILL.md missing")
    text = md.read_text()
    fm = front(text)
    if fm.get("name") != name:
        bad(f"{name}: frontmatter name is not the folder name")
    desc = fm.get("description", "")
    if not desc or len(desc) > 1024:
        bad(f"{name}: description missing or over 1024 chars")

    if "Use when" not in desc:
        bad(f"{name}: description has no 'Use when'")
    if len(text.splitlines()) > MAX_LINES:
        bad(f"{name}: SKILL.md over {MAX_LINES} lines")
    if len(text.encode()) > MAX_BYTES:
        bad(f"{name}: SKILL.md over {MAX_BYTES} bytes")
    if not re.search(r"^## Phase 1\b", text, re.MULTILINE) or not re.search(
        r"^## Phase 3\b", text, re.MULTILINE
    ):
        bad(f"{name}: SKILL.md has no Phase 1 .. Phase 3 headings")
    linked = set()
    for l in links(text):
        if not (d / l).is_file():
            bad(f"{name}: SKILL.md link does not resolve: {l}")
        linked.add(os.path.normpath(l))

    refs = sorted((d / "references").glob("*.md")) if (d / "references").is_dir() else []
    if not refs:
        bad(f"{name}: no references folder")
    for r in refs:
        rel = os.path.normpath(str(r.relative_to(d)))
        if rel not in linked:
            bad(f"{name}: reference not linked from SKILL.md: {rel}")
        body = r.read_text()
        if len(body.splitlines()) > MAX_REF_LINES:
            bad(f"{name}: {rel} over {MAX_REF_LINES} lines")
        if links(body):
            bad(f"{name}: {rel} links onward (references must be one level deep)")

    if not (d / "agents" / "openai.yaml").is_file():
        bad(f"{name}: agents/openai.yaml missing")
    for s in SHARED_SCRIPTS:
        if drifted(ROOT / "shared" / "scripts" / s, d / "scripts" / s):
            bad(f"{name}: scripts/{s} missing or differs from shared")
    for s in SHARED_REFS:
        if drifted(ROOT / "shared" / "references" / s, d / "references" / s):
            bad(f"{name}: references/{s} missing or differs from shared")
    for s, users in PARTIAL.items():
        if name in users and drifted(ROOT / "shared" / "partial" / s, d / "references" / s):
            bad(f"{name}: references/{s} missing or differs from shared/partial")


def check_scripts():
    for s in SHARED_SCRIPTS:
        p = ROOT / "shared" / "scripts" / s
        if not p.is_file():
            bad(f"shared/scripts/{s} missing")
            continue
        r = subprocess.run(
            [sys.executable, str(p), "--self-test"], capture_output=True, text=True, timeout=120, check=False
        )
        if r.returncode != 0 or "self-test ok" not in r.stdout:
            bad(f"shared/scripts/{s} self-test failed")


def check_repo():
    for f in [
        "README.md",
        "LICENSE",
        "install.sh",
        "assets/60db-token-factory-banner.svg",
        "scripts/sync.py",
    ]:
        if not (ROOT / f).is_file():
            bad(f"{f} missing")
    readme = (ROOT / "README.md").read_text() if (ROOT / "README.md").is_file() else ""
    if "assets/60db-token-factory-banner.svg" not in readme:
        bad("README has no banner")
    for s in SKILLS:
        if f"/{s}" not in readme:
            bad(f"README does not show /{s}")
    word = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    for mark in (
        f"{word[len(SKILLS)].capitalize()} skills for",
        f"skills-{len(SKILLS)}-",
        f"{word[len(SHARED_SCRIPTS)].capitalize()} small scripts",
        f"the {word[len(SHARED_SCRIPTS)]} scripts",
    ):
        if mark not in readme:
            bad(f"README count is stale: wants '{mark}'")
    version = (ROOT / "VERSION").read_text().strip() if (ROOT / "VERSION").is_file() else ""
    if not version or f"version-{version}-" not in readme:
        bad("README does not show the version in VERSION")


RELEASE_FILES = [
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
    ".agents/plugins/marketplace.json",
    "hooks/hooks.json",
    "assets/ubench-banner.svg",
    "assets/ubench-flow.svg",
]
README_MARKS = [
    "assets/ubench-banner.svg",
    "assets/ubench-flow.svg",
    "## Examples",
    "npx skills add uditgoenka/ubench",
    "/plugin marketplace add uditgoenka/ubench",
    "/plugin install ubench@ubench",
    "codex plugin marketplace add uditgoenka/ubench",
    "license-Apache--2.0-",
]


def read_json(path):
    try:
        data = json.loads((ROOT / path).read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def manifest_versions():
    claude, market, codex = (read_json(p) for p in RELEASE_FILES[:3])
    listed = market.get("plugins") or [{}]
    return [claude.get("version"), listed[0].get("version"), codex.get("version")]


def check_release():
    for f in RELEASE_FILES:
        if not (ROOT / f).is_file():
            bad(f"{f} missing")
    version = (ROOT / "VERSION").read_text().strip() if (ROOT / "VERSION").is_file() else ""
    if any(v != version for v in manifest_versions()):
        bad("a plugin manifest version differs from VERSION")
    hooks = (ROOT / "hooks/hooks.json").read_text() if (ROOT / "hooks/hooks.json").is_file() else ""
    for mode in ("stop", "pretool"):
        if f'ubench-build/scripts/hook.py\\" {mode}' not in hooks:
            bad(f"hooks/hooks.json does not run hook.py {mode}")
    readme = (ROOT / "README.md").read_text() if (ROOT / "README.md").is_file() else ""
    for mark in README_MARKS:
        if mark not in readme:
            bad(f"README lacks '{mark}'")
    licence = (ROOT / "LICENSE").read_text() if (ROOT / "LICENSE").is_file() else ""
    if "Apache License" not in licence[:200] or "license-MIT" in readme:
        bad("LICENSE and README must both say Apache 2.0")


# Next.js requires these file names under site/app, so only their folder path and content are scanned
NEXT_FILE = re.compile(r"(page|layout)\.tsx|(robots|sitemap)\.ts")


def scanned_name(f):
    p = Path(f)
    if f.startswith("site/app/") and NEXT_FILE.fullmatch(p.name):
        return str(p.parent).lower()
    return f.lower()


def check_terms():
    path = os.environ.get("UBENCH_DENYLIST", str(Path.home() / ".ubench-private" / "denylist.txt"))
    if not os.path.isfile(path):
        print("NOTE no private term list found, term scan skipped")
        return
    terms = [t.strip().lower() for t in Path(path).read_text().splitlines() if t.strip()]
    files = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-co", "--exclude-standard"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.split("\n")

    for f in filter(None, files):
        p = ROOT / f
        try:
            body = p.read_text(errors="replace").lower()
        except OSError:
            continue
        name = scanned_name(f)
        hits = sorted({t for t in terms if t in body or t in name})
        if hits:
            bad(f"{f}: {len(hits)} private or source term(s), first: {hits[0][:3]}***")


SCREEN_OWN = [r"ui\.py react", r"ui\.py slop"]
SCREEN_COVER = [
    ("react check", r"react score: 100"),
    ("ui slop check", r"ui score: 100"),
    ("score covers source only", r"rendered page"),
    ("false positive needs a reason", r"ubench-ignore: \S"),
]
OWN = {  # each SKILL.md itself must name these, not only a shared reference
    "ubench-plan": [
        r"arch\.py check",
        r"machine\.py check",
        r"architecture",
        r"climb\.py init",
        r"gates\.py plan",
        r"arch\.py fresh",
    ],
    "ubench-build": [
        r"arch\.py check",
        r"machine\.py check",
        r"climb\.py",
        r"gates\.py",
        r"architecture",
        r"oxlint",
        r"tsrs",
        r"scan\.py shape",
        r"scan\.py security",
        r"oxfmt",
        r"Missing tools",
    ]
    + SCREEN_OWN,
    "ubench-bug-hunter": [
        r"tracker\.py",
        r"machine\.py",
        r"climb\.py",
        r"tracker\.py repro",
        r"scan\.py security",
        r"Missing tools",
    ]
    + SCREEN_OWN,
    "ubench-convert": [
        r"tracker\.py new plan",
        r"architecture-redesign",
        r"gates\.py redesign",
        r"arch\.py check",
        r"scan\.py shape",
        r"climb\.py init",
        r"github\.com/uditgoenka/ubench",
    ],
    "ubench-security-audit": [
        r"consent\.py check",
        r"audit\.py new",
        r"audit\.py finding",
        r"tracker\.csv",
        r"60db\.ai/token-factory",
        r"tracker\.py",
        r"climb\.py init",
        r"gates\.py audit",
        r"Missing tools",
    ],
}

COVER = {
    "ubench-plan": [
        ("brief contract", r"Outcome\W+Constraints\W+Non-goals\W+Acceptance criteria"),
        ("options carry their weak point", r"load-bearing assumption"),
        ("first failure", r"fails first"),
        ("question frontier", r"frontier"),
        ("recommended answers", r"recommended answer"),
        ("facts are looked up", r"look (it|them) up"),
        ("glossary", r"glossary"),
        ("decision records", r"\bADR\b"),
        ("decision record bar", r"hard to reverse"),
        ("architecture: domain", r"domain-driven"),
        ("architecture: events", r"event-driven"),
        ("architecture: ports", r"ports and adapters"),
        ("architecture: monolith", r"modular monolith"),
        ("architecture: layered", r"layered"),
        ("architecture: services", r"microservices"),
        ("architecture: serverless", r"serverless"),
        ("architecture: forces", r"fails first when"),
        ("boundary check", r"arch\.py check"),
        ("state table check", r"machine\.py check"),
        ("user stories", r"user stor"),
        ("task tracker", r"Tasks\.md"),
        ("numbered folder", r"tracker\.py new plan"),
        ("new feature mode", r"new feature"),
        ("new project verdict", r"project: new"),
        ("default stack has an opt-out", r"says no"),
        ("plan score", r"plan problems"),
        ("keeper commands", r"climb\.py holdout"),
        ("done-checker", r"gates\.py"),
        ("hand off", r"ubench-build"),
    ],
    "ubench-build": SCREEN_COVER
    + [
        ("inherited ledger is read before it runs", r"inherited ledger"),
        ("request is reread before the report", r"reread the request"),
        ("test first", r"red\W+green\W+refactor"),
        ("vertical slices", r"vertical slice"),
        ("public seam", r"public (seam|interface)"),
        ("score keeper start", r"climb\.py init"),
        ("score keeper step", r"climb\.py try"),
        ("done-checker", r"gates\.py run"),
        ("four passes", r"four passes"),
        ("property tests", r"property test"),
        ("model check", r"everystate"),
        ("mutation", r"mutation"),
        ("state table check", r"machine\.py check"),
        ("one owner", r"owner function"),
        ("modes", r"enforce"),
        ("25 options", r"25 options"),
        ("frontend proof", r"real browser"),
        ("frontend states", r"empty, loading and error"),
        ("untangle", r"special case"),
        ("comments", r"comment"),
        ("review reads the flow", r"whole flow"),
        ("task tracker", r"Tasks\.md"),
        ("boundary check", r"arch\.py check"),
        ("dependency direction", r"dependency direction"),
        ("style proof", r"proof for the chosen style"),
        ("lint migration", r"one rule per commit"),
        ("type check", r"--noEmit"),
        ("shape gate", r"deep_nesting"),
        ("secret handling", r"rotate"),
        ("agent setup scan", r"agent setup"),
        ("fast path asks first", r"Ask the user every time"),
        ("fast path proof", r"recorded calls"),
        ("test pruning", r"cannot fail"),
        ("suppression audit", r"suppression"),
        ("keeper commands", r"climb\.py holdout"),
    ],
    "ubench-bug-hunter": SCREEN_COVER
    + [
        ("numbered folder", r"tracker\.py new hunt"),
        ("bug ledger", r"tracker\.py bug"),
        ("proof column", r"how_reproduced"),
        ("property tests", r"property test"),
        ("model check", r"everystate"),
        ("mutation", r"mutation"),
        ("raw writes", r"raw write"),
        ("real data", r"real data"),
        ("lost races", r"lost race"),
        ("handoff", r"handoff"),
        ("loop end", r"no new"),
        ("state table check", r"machine\.py"),
        ("modes", r"enforce"),
        ("score keeper", r"climb\.py"),
        ("hunt-wide score", r"failing: "),
        ("new bug relocks", r"relock"),
        ("secret handling", r"rotate"),
        ("keeper commands", r"climb\.py holdout"),
    ],
    "ubench-convert": [
        ("numbered folder", r"tracker\.py new plan"),
        ("redesign folder", r"architecture-redesign"),
        ("redesign score", r"redesign problems"),
        ("whole codebase", r"whole codebase"),
        ("catalog: strangler", r"strangler"),
        ("catalog: anti-corruption", r"anti-corruption"),
        ("catalog: outbox", r"outbox"),
        ("catalog: saga", r"saga"),
        ("catalog: vertical slices", r"vertical slice"),
        ("catalog is a menu", r"fails first when"),
        ("before and after", r"before and after"),
        ("core issues carry evidence", r"file:line"),
        ("root cause first", r"root cause"),
        ("one fix behind many problems", r"one fix"),
        ("import graph", r"import graph"),
        ("files that change together", r"change together"),
        ("implicit machines", r"implicit"),
        ("one owner", r"owner function"),
        ("kill list", r"kill list"),
        ("test pruning", r"cannot fail"),
        ("suppression audit", r"suppression"),
        ("size target is measured", r"50%"),
        ("same language", r"same language"),
        ("behaviour pinned before a move", r"pin"),
        ("approval per phase", r"approval"),
        ("missing skills are offered", r"not installed"),
        ("plain reports", r"Simplified Technical English"),
        ("answer first", r"bottom line"),
        ("handover shape", r"SBAR"),
        ("hands to plan", r"ubench-plan"),
        ("hands to build", r"ubench-build"),
        ("keeper commands", r"climb\.py holdout"),
    ],
    "ubench-security-audit": [
        ("consent gate first", r"consent\.py check"),
        ("consent names the risk", r"ban"),
        ("consent is per-run", r"asked"),
        ("model disclosure", r"60db\.ai/token-factory"),
        ("numbered run folder", r"audit\.py new"),
        ("pre-filled tracker", r"VAPT"),
        ("tracker columns", r"Test \| Category \| Tool \| Status"),
        ("status values", r"not run"),
        ("severity per finding", r"CVSS"),
        ("OWASP 2025 mapping", r"OWASP Top 10"),
        ("LLM mapping", r"OWASP LLM Top 10"),
        ("findings register", r"reproduction"),
        ("redaction rule", r"redact"),
        ("no destructive run", r"least-invasive"),
        ("staging first", r"staging"),
        ("prod needs a typed yes", r"PROD WRITE APPROVED"),
        ("phases gate intrusive", r"Phase 0"),
        ("evidence link column", r"evidence"),
        ("owner column", r"Owner"),
        ("re-test checklist", r"re-test"),
        ("remediation plan", r"remediation"),
        ("executive summary", r"Executive summary"),
        ("auth gate before anything", r"in-scope"),
        ("own infra only", r"third-party"),
        ("secret handling", r"rotate"),
        ("agent setup scan", r"agent setup"),
        ("score keeper", r"climb\.py"),
        ("done-checker", r"gates\.py"),
        ("keeper commands", r"climb\.py holdout"),
    ],
}


LESSONS = {  # a field lesson sits in the reference that owns it, in every skill that ships that file
    "field-lessons.md": [
        ("shadow acts on the same record", r"same record"),
        ("a repeat writes nothing", r"writes nothing"),
        ("side effects only on written", r"side effects? run only"),
        ("missing is not zero", r"missing is not zero"),
        ("recovery repeats the main path", r"both act"),
        ("whole-record rebuild drops fields", r"whole-record rebuild"),
        ("fake built from the real module", r"real module"),
        ("catch-all hides the crash", r"named marker"),
        ("proof takes the fixed path", r"takes the fixed path"),
        ("bar follows the suite", r"raise the bar"),
        ("the scanner is tested", r"scanner is code"),
        ("flags read at call time", r"call time"),
        ("rejected suspects are pinned", r"by luck"),
        ("provider swap replays real answers", r"saved real responses"),
        ("time-compressed run is labelled", r"time-compressed"),
        ("null handling kept on a move", r"null handling"),
    ],
    "state-machines.md": [
        ("pin a writer before it moves", r"pin its output"),
        ("shadow log read beyond crashes", r"non-fatal"),
    ],
    "formal-checks.md": [
        ("commit before a hand mutation", r"commit the file before"),
        ("missing tool is installed", r"second lockfile"),
        ("failed install keeps the gate open", r"gate stays open"),
    ],
    "score-keeper.md": [("raise after a relock adds cases", r"after a relock")],
    "quality.md": [
        ("formatter gate", r"oxfmt --check"),
        ("formatter migration", r"--migrate"),
        ("formatter floor version", r"0\.81\.0"),
        ("syntax before types", r"syntax error"),
        ("setup does not wait for a yes", r"Do not ask first"),
    ],
    "review.md": [("review round cap", r"hard stop")],
    "tdd.md": [("fake built from the real module", r"real module")],
    "frontend.md": [
        ("late-mounted content", r"own entrance"),
        ("page load never saves", r"page load never saves"),
    ],
    "hunt-methods.md": [
        ("logs carry a level", r"severity level"),
        ("screen state", r"page load"),
        ("unknown read as zero", r"read as zero"),
        ("recovery acts twice", r"recovery path"),
        ("whole-record replace", r"whole record"),
    ],
}


def drifted(a, b):
    return not b.is_file() or not a.is_file() or a.read_bytes() != b.read_bytes()


def check_lessons():
    for fname, marks in LESSONS.items():
        homes = [p for p in (ROOT / "skills" / s / "references" / fname for s in SKILLS) if p.is_file()]
        if not homes:
            bad(f"{fname}: no skill ships this reference")
        for p, (label, rx) in ((p, m) for p in homes for m in marks):
            if not re.search(rx, p.read_text(), re.IGNORECASE):
                bad(f"{p.parent.parent.name}: lesson not found in {fname}: {label}")


def check_cover():
    for name, marks in COVER.items():
        d = ROOT / "skills" / name
        own = (d / "SKILL.md").read_text() if (d / "SKILL.md").is_file() else ""
        text = "\n".join(p.read_text() for p in sorted(d.rglob("*.md")))
        if not re.search(r"depth pass", own, re.IGNORECASE) or not re.search(
            r"top professional", text, re.IGNORECASE
        ):
            bad(
                f"{name}: no depth pass (what a top professional "
                f"would do, raw material, methods, outside proof)"
            )
        for rx in OWN[name]:
            if not re.search(rx, own, re.IGNORECASE):
                bad(f"{name}: SKILL.md itself does not name: {rx}")
        for label, rx in marks:
            if not re.search(rx, text, re.IGNORECASE):
                bad(f"{name}: method not found: {label}")


for s in SKILLS:
    check_skill(s)
check_scripts()
check_repo()
check_release()
check_terms()
check_cover()
check_lessons()
print(f"problems: {len(problems)}")
