#!/usr/bin/env python3
"""Audit tracker. Numbered run folders and a tracker.csv the audit phases fill in.
The script owns ids, the seeded rows and the status changes, so a tracker cannot drift
by hand. Deliverables are checked by gates.py audit; this script only makes and fills them."""

import csv
import re
import sys
import tempfile
from pathlib import Path

COLS = ["Test", "Category", "Tool", "Status", "Severity", "Owner", "Last run", "Evidence"]
STATUSES = ("not run", "pass", "warn", "fail")
HEAD = ",".join(COLS) + "\n"
# (Test, Category, Tool, Status, Severity, Owner, Last run, Evidence) — pre-filled with
# the owner's current results so the agent never re-reports them as new.
SEED = [
    ("VAPT", "Dynamic (staging)", "manual VAPT", "pass", "-", "owner", "", "VAPT report"),
    (
        "Cookie Secure/HttpOnly/SameSite flags",
        "Dynamic (staging)",
        "better-testing cookies",
        "fail",
        "medium",
        "audit",
        "",
        "VAPT report: 21 cookies",
    ),
    (
        "2 critical XSS, 4 stored-XSS warnings",
        "Dynamic (staging)",
        "better-testing xss_scan",
        "warn",
        "critical",
        "audit",
        "",
        "pen-test report",
    ),
    (
        "OWASP Top 10 re-check",
        "Dynamic (staging)",
        "scan.py security",
        "fail",
        "medium",
        "audit",
        "",
        "OWASP report",
    ),
    ("SAST", "Code & build", "scan.py security", "not run", "-", "audit", "", ""),
    (
        "SCA dependency CVEs",
        "Code & build",
        "npm audit / pip-audit / cargo audit",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    ("Secrets in code and git history", "Code & build", "scan.py security", "not run", "-", "audit", "", ""),
    ("IaC misconfigurations", "Code & build", "trivy config if installed", "not run", "-", "audit", "", ""),
    ("Container image CVEs", "Code & build", "trivy image if installed", "not run", "-", "audit", "", ""),
    ("SBOM / supply chain", "Code & build", "syft / cyclonedx if installed", "not run", "-", "audit", "", ""),
    (
        "DAST crawl of the staging app",
        "Dynamic (staging)",
        "zap baseline scan if installed",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    (
        "API authz / IDOR probes",
        "Dynamic (staging)",
        "manual + scan.py security",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    ("SQL injection probes", "Dynamic (staging)", "manual, non-destructive", "not run", "-", "audit", "", ""),
    (
        "TLS and security headers",
        "Dynamic (staging)",
        "testssl.sh / curl -I",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    ("Host port and service scan", "Infrastructure", "nmap if installed", "not run", "-", "audit", "", ""),
    (
        "Cloud posture (buckets, SGs, IAM)",
        "Infrastructure",
        "cloud CLI read-only",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    ("Sensitive data in logs and stores", "Infrastructure", "grep + manual", "not run", "-", "audit", "", ""),
    (
        "LLM/agent red-team (prompt injection)",
        "AI product",
        "manual per OWASP LLM Top 10",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    # --- from an external pentest of a live SaaS (Dec 2026) ---
    (
        "DNS hygiene: dangling CNAMEs and lapsed services",
        "Infrastructure",
        "dig + manual (dnstwist if installed)",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    (
        "Email spoofing: DKIM/SPF/DMARC triple",
        "Infrastructure",
        "dig TXT on selectors, mxtoolbox or dmarcian if installed",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    (
        "WAF/CDN presence and origin exposure",
        "Infrastructure",
        "curl -I on apex vs API; cf-ray header check",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    (
        "OAuth client registration and consent scopes",
        "Dynamic (staging)",
        "manual sessionless-registration probe",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    (
        "Rate limiting and lockout on auth paths",
        "Dynamic (staging)",
        "manual <=5 req/s probes",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    (
        "NoSQL operator injection ($regex, $ne, $where)",
        "Dynamic (staging)",
        "manual, non-destructive",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    (
        "SSRF via connector/webhook URL fetchers",
        "Dynamic (staging)",
        "manual, internal-host probes PoC only",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    (
        "Enum/validation leaks on invites and consent links",
        "Dynamic (staging)",
        "manual",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    (
        "Signup duplicate-email and auth-backend split",
        "Dynamic (staging)",
        "manual, no bulk account creation",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    (
        "User enumeration oracle (timing + distinct errors)",
        "Dynamic (staging)",
        "manual timing comparison",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
    (
        "CORS origin reflection and WAF-bypass headers",
        "Dynamic (staging)",
        "curl with arbitrary Origin",
        "not run",
        "-",
        "audit",
        "",
        "",
    ),
]

FINDING_COLS = [
    "id",
    "title",
    "asset",
    "severity",
    "cvss",
    "owasp_2025",
    "owasp_llm",
    "reproduction",
    "evidence",
    "fix",
    "owner",
    "status",
]
FINDING_HEAD = ",".join(FINDING_COLS) + "\n"


def quote(c):
    c = str(c)
    return f'"{c}"' if ('"' in c or "," in c) else c


def new(slug, root="."):
    """Creates security-audit/NN-slug/ with the pre-filled tracker.csv. Prints the path."""
    base = Path(root) / "security-audit"
    base.mkdir(parents=True, exist_ok=True)
    nums = [int(m.group(1)) for p in base.iterdir() for m in [re.match(r"(\d+)-", p.name)] if m]
    name = re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-")
    d = base / f"{max(nums, default=0) + 1:02d}-{name}"
    d.mkdir()
    (d / "tracker.csv").write_text(HEAD + "".join(",".join(quote(c) for c in row) + "\n" for row in SEED))
    return d


def rows(path):
    with Path(path).open(newline="") as f:
        return list(csv.DictReader(f))


def write(path, rs):
    with Path(path).open("w", newline="") as f:
        f.write(HEAD)
        f.writelines(",".join(quote(r.get(c, "")) for c in COLS) + "\n" for r in rs)


def set_row(path, test, **fields):
    """Sets columns of the row whose Test matches exactly (case-insensitive)."""
    rs = rows(path)
    hit = next((r for r in rs if r["Test"].lower() == test.lower()), None)
    if hit is None:
        sys.exit(f"no tracker row named {test!r}: rows are set by their exact Test name")
    for k, v in fields.items():
        k = k.replace("_", " ").strip().capitalize() if k not in COLS else k
        if k not in COLS:
            sys.exit(f"unknown column {k!r}")
        if k == "Status" and v not in STATUSES:
            sys.exit(f"status must be one of {', '.join(STATUSES)}")
        hit[k] = v
    write(path, rs)
    return hit


def finding(folder, **fields):
    """Appends one finding to 02-findings.csv with the next id. Prints the id."""
    p = Path(folder) / "02-findings.csv"
    if not p.is_file():
        p.write_text(FINDING_HEAD)
    n = len(rows(p)) + 1 if p.read_text().strip() != FINDING_HEAD.strip() else 1
    rid = f"F{n:03d}"
    with p.open("a", newline="") as f:
        f.write(",".join(quote(fields.get(c, "")) for c in FINDING_COLS) + "\n")
    return rid


def self_test():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        f1 = new("demo", str(d))
        assert f1.name == "01-demo", f1.name
        tr = f1 / "tracker.csv"
        rs = rows(tr)
        assert len(rs) == len(SEED), f"{len(rs)} rows, want {len(SEED)}"
        assert rs[0]["Test"] == "VAPT" and rs[0]["Status"] == "pass"
        assert rs[1]["Status"] == "fail" and rs[2]["Severity"] == "critical"
        set_row(tr, "vapt", status="warn", last_run="2026-12-05")
        assert rows(tr)[0]["Status"] == "warn" and rows(tr)[0]["Last run"] == "2026-12-05"
        rid = finding(
            f1,
            title="xss in comment form",
            severity="critical",
            reproduction="open the page as a visitor, the script runs",
        )
        assert rid == "F001" and "xss in comment form" in (f1 / "02-findings.csv").read_text()
        f2 = new("second", str(d))
        assert f2.name == "02-second", f2.name
        for bad_call, why in [
            (lambda: set_row(tr, "nope", status="pass"), "no tracker row"),
            (lambda: set_row(tr, "VAPT", status="bogus"), "status must be one of"),
            (lambda: set_row(tr, "VAPT", Bogus="x"), "unknown column"),
        ]:
            try:
                bad_call()
                raise AssertionError(why)
            except SystemExit as e:
                assert why in str(e)
    print("self-test ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif len(a) == 2 and a[0] == "new":
        print(new(a[1]))
    elif len(a) >= 3 and a[0] == "set":
        fields = {}
        for kv in a[3:]:
            k, v = kv.split("=", 1)
            fields[k] = v
        set_row(a[1], a[2], **fields)
    elif len(a) >= 2 and a[0] == "finding":
        fields = {}
        for kv in a[2:]:
            k, v = kv.split("=", 1)
            fields[k.replace("-", "_")] = v
        print(finding(a[1], **fields))
    else:
        sys.exit("usage: audit.py new SLUG | set TRACKER 'TEST NAME' k=v... | finding FOLDER k=v...")
