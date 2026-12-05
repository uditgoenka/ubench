#!/usr/bin/env python3
"""Builds the PDF report of one audit run folder. Reads tracker.csv and 02-findings.csv,
writes report.pdf beside them. Private by default: the report carries the owner's own
findings, so it stays inside the run folder and is never committed or published.

The report mirrors a professional external pentest: cover page, executive summary with a
risk table, what held up, findings grouped by severity with evidence, and a remediation
roadmap on a P0/P1/P2 ladder. A confidential line on every page.

usage: report.py FOLDER [--title TEXT]
"""

import csv
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        HRFlowable,
        KeepTogether,
        PageBreak,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )
except ImportError:
    sys.exit("reportlab is required: pip install reportlab (or uv tool install reportlab)")

CONFIDENTIAL = "Confidential - the owner's copy; never publish or commit this file"
HELD_NOTE = "These controls were tested and held. They bound the reach of every finding."
INK = colors.HexColor("#111827")
MUTED = colors.HexColor("#4B5563")
LINE = colors.HexColor("#E5E7EB")
HEAD_BG = colors.HexColor("#F3F4F6")
SEV_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}
SEV_COLOR = {
    "critical": colors.HexColor("#B91C1C"),
    "high": colors.HexColor("#DC2626"),
    "medium": colors.HexColor("#D97706"),
    "low": colors.HexColor("#2563EB"),
}
KIND = "Assessment type: phased audit - static scans, staged dynamic checks, authorized scope"
TOOLING = "Tooling: scan.py static rules, repo dependency audits, manual authorized probes"
FIELDS = (("Reproduction.", "reproduction"), ("Evidence.", "evidence"), ("Remediation.", "fix"))
LADDER = [
    ("P0 - this week", ("critical", "high"), "exploit-ready without a special setup; fix first"),
    ("P1 - this month", ("medium",), "config-fixable items a scanner would catch next time"),
    ("P2 - the quarter", ("low",), "hardening that raises attacker cost"),
]
TRACKER_COLS = ["Test", "Category", "Tool", "Status", "Severity", "Evidence"]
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


def esc(t):
    """Escapes text for reportlab's mini-HTML, so a finding cannot inject markup."""
    t = str(t)
    for a, b in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ("\n", "<br/>")):
        t = t.replace(a, b)
    return t


def load_rows(path, cols):
    p = Path(path)
    if not p.exists():
        return []
    with p.open(newline="") as f:
        return [{c: r.get(c, "") for c in cols} for r in csv.DictReader(f)]


def run_title(folder):
    """'03-member-portal' -> '03 - Member portal'."""
    m = re.match(r"(\d+)-(.+)", folder.name)
    if not m:
        return folder.name
    words = m.group(2).replace("-", " ")
    return f"{int(m.group(1)):02d} - {words.capitalize()}"


def git_out(folder, *args):
    """One line of git output for the repo holding FOLDER, or None outside a repo."""
    try:
        r = subprocess.run(["git", "-C", str(folder), *args], capture_output=True, text=True, check=True)
    except (subprocess.CalledProcessError, OSError):
        return None
    return r.stdout.strip()


def keep_private(folder):
    """Adds the run folder to the repo's local exclude list, so the report never lands in a
    commit. That list is local to this checkout: nothing tracked changes. Outside a git repo
    there is nothing to do."""
    rel = git_out(folder, "rev-parse", "--show-prefix")
    # --git-path prints a path relative to where git ran, so ask for the absolute one
    path = git_out(folder, "rev-parse", "--path-format=absolute", "--git-path", "info/exclude")
    if rel is None or path is None:
        return None

    rule = "/" + rel.strip("/")  # the prefix already ends with the run folder
    if rule == "/":
        print("not excluded: the run folder is the repo root itself")
        return None

    exclude = Path(path)
    text = exclude.read_text() if exclude.exists() else ""
    if rule in text.splitlines():
        return exclude
    exclude.parent.mkdir(parents=True, exist_ok=True)
    head = "" if not text or text.endswith("\n") else "\n"
    exclude.write_text(text + head + rule + "\n")
    print(f"kept private: {rule} added to {exclude}")
    return exclude


def sev_style(sheet, name, color):
    return ParagraphStyle(f"sev-{name}", parent=sheet["BodyText"], fontSize=8.5, leading=10, textColor=color)


def styles():
    s = getSampleStyleSheet()
    body = ParagraphStyle("Body", parent=s["BodyText"], fontSize=9.5, leading=13)
    small = ParagraphStyle("Small", parent=body, fontSize=8, leading=10, textColor=MUTED)
    return {
        "title": ParagraphStyle("H1", parent=s["Title"], fontSize=22, leading=26, spaceAfter=2),
        "h2": ParagraphStyle(
            "H2", parent=s["Heading1"], fontSize=15, leading=19, spaceBefore=14, spaceAfter=6, textColor=INK
        ),
        "h3": ParagraphStyle(
            "H3", parent=s["Heading1"], fontSize=12, leading=15, spaceBefore=10, spaceAfter=3, textColor=INK
        ),
        "body": body,
        "small": small,
        "sev": {k: sev_style(s, k, v) for k, v in SEV_COLOR.items()},
    }


def grid(rows, widths, size=8):
    """A bordered table with a shaded header row. Widths are in millimetres."""
    t = Table(rows, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), size),
                ("GRID", (0, 0), (-1, -1), 0.4, LINE),
                ("BACKGROUND", (0, 0), (-1, 0), HEAD_BG),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return t


def cover(title, n_findings, st):
    sub = ParagraphStyle("T", parent=st["title"], fontSize=15, leading=19, textColor=MUTED)
    return [
        Spacer(1, 52 * mm),
        Paragraph("Security Audit Report", st["title"]),
        Spacer(1, 3 * mm),
        Paragraph(esc(title), sub),
        Spacer(1, 8 * mm),
        HRFlowable(width="100%", thickness=0.6, color=LINE),
        Spacer(1, 6 * mm),
        Paragraph(f"Report date: {date.today().isoformat()}", st["body"]),
        Paragraph(KIND, st["body"]),
        Paragraph(TOOLING, st["body"]),
        Paragraph(f"Findings: {n_findings}", st["body"]),
        Paragraph(CONFIDENTIAL, st["small"]),
    ]


def executive(tracker, findings, st):
    severities = [f["severity"].lower() for f in findings]
    counts = {s: severities.count(s) for s in SEV_RANK}

    statuses = [t["Status"].strip().lower() for t in tracker]
    held = [t for t, s in zip(tracker, statuses) if s == "pass"]
    failed = [t for t, s in zip(tracker, statuses) if s == "fail"]

    summary = (
        f"This audit recorded {len(findings)} findings: "
        f"{counts['critical']} critical, {counts['high']} high, "
        f"{counts['medium']} medium, {counts['low']} low. "
        f"{len(failed)} tracker tests failed and {len(held)} passed as verified secure. "
        "Each finding carries a reproduction someone else can run."
    )
    el = [PageBreak(), Paragraph("1. Executive summary", st["h2"]), Paragraph(summary, st["body"])]

    if findings:
        rows = [["Issue", "Severity", "Status"]]
        for f in findings:
            sev = Paragraph(f["severity"].upper(), st["sev"].get(f["severity"].lower(), st["body"]))
            rows.append([esc(f["title"][:72]), sev, esc(f["status"] or "open")])
        el += [Spacer(1, 4 * mm), Paragraph("Risk at a glance", st["h3"]), grid(rows, (104, 22, 30), 8.5)]

    if held:
        rows = [["Control", "Tool", "Evidence"]]
        for t in held:
            evidence = (t["Evidence"] or "-")[:90]
            rows.append([esc(t["Test"]), esc(t["Tool"]), esc(evidence)])
        el += [
            Spacer(1, 5 * mm),
            Paragraph("2. Verified secure", st["h2"]),
            Paragraph(HELD_NOTE, st["body"]),
            grid(rows, (52, 40, 64)),
        ]
    return el


def meta_line(f, st):
    """asset, severity and scores on one line; the severity carries its colour."""
    sev = f["severity"].lower()
    color = SEV_COLOR.get(sev, colors.black).hexval()
    label = esc(sev.upper() or "-")
    parts = [f"asset: {esc(f['asset'] or '-')}", f"severity: <font color='{color}'>{label}</font>"]
    for label, col in (("CVSS", "cvss"), ("OWASP", "owasp_2025"), ("LLM", "owasp_llm")):
        if f[col]:
            parts.append(f"{label} {esc(f[col])}")
    return Paragraph(" · ".join(parts), st["body"])


def findings_section(findings, st):
    el = [PageBreak(), Paragraph(f"3. Findings ({len(findings)})", st["h2"])]
    if not findings:
        el.append(Paragraph("No findings recorded in this run.", st["body"]))

    for f in findings:
        block = [Paragraph(f"{esc(f['id'])} &nbsp; {esc(f['title'])}", st["h3"]), meta_line(f, st)]
        for label, col in FIELDS:
            if f[col]:
                block.append(Paragraph(f"<b>{label}</b> {esc(f[col])}", st["body"]))
        if f["owner"]:
            owner = "<b>Owner.</b> " + esc(f["owner"]) + " · status: " + esc(f["status"] or "open")
            block.append(Paragraph(owner, st["small"]))
        el.append(KeepTogether(block))
    return el


def roadmap(findings, st):
    el = [PageBreak(), Paragraph("4. Remediation roadmap", st["h2"])]
    for label, sevs, hint in LADDER:
        group = [f for f in findings if f["severity"].lower() in sevs]
        el.append(Paragraph(f"{label} ({len(group)})", st["h3"]))
        el.append(Paragraph(hint, st["small"]))
        if not group:
            el.append(Paragraph("nothing in this rung", st["small"]))
        for f in group:
            fix = esc(f["fix"] or "fix per finding")[:140]
            el.append(Paragraph(f"• {esc(f['id'])} {esc(f['title'])} — {fix}", st["body"]))

    tail = "Every claim above is reproducible from the tracker and findings register in this run folder. "
    el += [Spacer(1, 8 * mm), Paragraph(tail + CONFIDENTIAL, st["small"])]
    return el


def build(folder, title=None):
    folder = Path(folder)
    tracker = load_rows(folder / "tracker.csv", TRACKER_COLS)
    findings = load_rows(folder / "02-findings.csv", FINDING_COLS)
    findings.sort(key=lambda f: (SEV_RANK.get(f["severity"].lower(), 9), f["id"]))
    title = title or run_title(folder)
    st = styles()

    def footer(canvas, _doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(18 * mm, 10 * mm, CONFIDENTIAL)
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"{canvas.getPageNumber()}")
        canvas.restoreState()

    out = folder / "report.pdf"
    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=18 * mm,
        title=f"Security audit - {title}",
        author="ubench-security-audit",
    )
    el = cover(title, len(findings), st)
    el += executive(tracker, findings, st)
    el += findings_section(findings, st)
    el += roadmap(findings, st)
    doc.build(el, onFirstPage=footer, onLaterPages=footer)
    keep_private(folder)
    return out


def write_csv(path, header, *rows):
    import io

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    Path(path).write_text(buf.getvalue())


def demo_finding(id, title, severity, cvss, owasp, reproduction):
    """One findings-register row in column order, with the optional fields filled."""
    row = dict.fromkeys(FINDING_COLS, "")
    row.update(id=id, title=title, severity=severity, cvss=cvss, owasp_2025=owasp)
    row.update(reproduction=reproduction, fix="fix it", owner="web", status="open")
    return [row[c] for c in FINDING_COLS]


def self_test():
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        run = Path(d) / "01-demo"
        run.mkdir()
        write_csv(
            run / "tracker.csv",
            ["Test", "Category", "Tool", "Status", "Severity", "Evidence"],
            ["JWT forgery", "Auth", "manual", "pass", "-", "signed tokens rejected"],
            ["Cookie flags", "Dynamic", "curl", "fail", "medium", "21 cookies"],
        )
        write_csv(
            run / "02-findings.csv",
            FINDING_COLS,
            demo_finding("F-01", "Demo weak TLS", "LOW", "3.1", "A02", "TLS 1.0 accepted"),
            demo_finding("F-02", "Demo open registration", "HIGH", "7.5", "A07", "POST /register"),
        )  # low first on purpose: the report must sort high before it
        out = build(run, "01 - Demo")
        raw = out.read_bytes()
        assert raw[:5] == b"%PDF-" and len(raw) > 4000, "a real PDF came out"
        assert keep_private(run) is None, "outside a git repo there is nothing to exclude"
        assert run_title(Path("07-member-portal")) == "07 - Member portal"

        # inside a git repo the run folder is excluded locally, and git agrees
        repo = Path(d) / "repo"
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        run2 = repo / "security-audit" / "02-demo"
        run2.mkdir(parents=True)
        write_csv(run2 / "tracker.csv", ["Test", "Status"], ["nmap", "pass"])
        build(run2, "02 - Demo")
        ignored = subprocess.run(
            ["git", "-C", str(repo), "check-ignore", "-q", "security-audit/02-demo/report.pdf"], check=False
        )
        assert ignored.returncode == 0, "git must ignore the report"
        build(run2, "02 - Demo")  # a second run adds the rule once, never twice
        exclude = (repo / ".git" / "info" / "exclude").read_text()
        assert exclude.count("02-demo") == 1, "the rule is written once"

        # a run folder that is the repo root is never excluded (that would hide every file)
        write_csv(repo / "tracker.csv", ["Test", "Status"], ["nmap", "pass"])
        build(repo, "root")
        assert (repo / ".git" / "info" / "exclude").read_text().count("\n/\n") == 0
    print("self-test ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif len(a) == 3 and a[1] == "--title":
        print(build(a[0], title=a[2]))
    elif len(a) == 1:
        print(build(a[0]))
    else:
        sys.exit("usage: report_pdf.py FOLDER [--title TEXT] | report_pdf.py --self-test")
