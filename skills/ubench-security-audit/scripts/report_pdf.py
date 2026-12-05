#!/usr/bin/env python3
"""Builds the PDF report of one audit run folder. Reads tracker.csv and 02-findings.csv,
writes report.pdf beside them. Private by default: the report carries the client's own
findings, so it stays inside the run folder and is never committed or published.

The report mirrors a professional external pentest: cover page, executive summary with a
risk table, what held up, findings grouped by severity with evidence, and a remediation
roadmap on a P0/P1/P2 ladder. Confidential marking on every page.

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
    sys.exit("reportlab is required: pip install reportlab (or uv tool install with reportlab)")

CONFIDENTIAL = "Confidential - the owner's copy; never publish or commit this file"
SEV_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}
SEV_COLOR = {
    "critical": colors.HexColor("#B91C1C"),
    "high": colors.HexColor("#DC2626"),
    "medium": colors.HexColor("#D97706"),
    "low": colors.HexColor("#2563EB"),
}


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")


def load_rows(path, cols):
    p = Path(path)
    if not p.exists():
        return []
    with p.open(newline="") as f:
        return [{c: r.get(c, "") for c in cols} for r in csv.DictReader(f)]


def run_title(folder):
    """'03-member-portal' -> '03 - Member Portal'."""
    m = re.match(r"(\d+)-(.+)", folder.name)
    if not m:
        return folder.name
    words = m.group(2).replace("-", " ")
    return f"{int(m.group(1)):02d} - {words.capitalize()}"


def build(folder, title=None):
    folder = Path(folder)
    tracker = load_rows(
        folder / "tracker.csv", ["Test", "Category", "Tool", "Status", "Severity", "Evidence"]
    )
    findings = load_rows(
        folder / "02-findings.csv",
        [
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
        ],
    )
    findings.sort(key=lambda f: (SEV_RANK.get(f["severity"].lower(), 9), f["id"]))
    title = title or run_title(folder)

    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Title"], fontSize=22, leading=26, spaceAfter=2)
    h2 = ParagraphStyle(
        "H2",
        parent=styles["Heading1"],
        fontSize=15,
        leading=19,
        spaceBefore=14,
        spaceAfter=6,
        textColor=colors.HexColor("#111827"),
    )
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=9.5, leading=13)
    small = ParagraphStyle("Small", parent=body, fontSize=8, leading=10, textColor=colors.HexColor("#4B5563"))
    sev_p = {
        s: ParagraphStyle(f"sev-{s}", parent=styles["BodyText"], fontSize=8.5, leading=10, textColor=c)
        for s, c in SEV_COLOR.items()
    }

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(colors.HexColor("#9CA3AF"))
        canvas.drawString(18 * mm, 10 * mm, CONFIDENTIAL)
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"{canvas.getPageNumber()}")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(folder / "report.pdf"),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=18 * mm,
        title=f"Security audit - {title}",
        author="ubench-security-audit",
    )
    el = []

    # --- cover ---
    el.append(Spacer(1, 52 * mm))
    el.append(Paragraph("Security Audit Report", h1))
    el.append(Spacer(1, 3 * mm))
    el.append(
        Paragraph(
            esc(title),
            ParagraphStyle("T", parent=h1, fontSize=15, leading=19, textColor=colors.HexColor("#374151")),
        )
    )
    el.append(Spacer(1, 8 * mm))
    el.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#D1D5DB")))
    el.append(Spacer(1, 6 * mm))
    el.append(Paragraph(f"Report date: {date.today().isoformat()}", body))
    el.append(
        Paragraph(
            "Assessment type: phased audit - static scans, staged dynamic checks, authorized scope", body
        )
    )
    el.append(
        Paragraph("Tooling: scan.py static rules, repo dependency audits, manual authorized probes", body)
    )
    el.append(Paragraph(f"Findings: {len(findings)}", body))
    el.append(Paragraph(CONFIDENTIAL, small))

    # --- executive summary ---
    el.append(PageBreak())
    el.append(Paragraph("1. Executive summary", h2))
    counts = {s: sum(1 for f in findings if f["severity"].lower() == s) for s in SEV_RANK}
    held = [t for t in tracker if t["Status"].strip().lower() == "pass"]
    failed = [t for t in tracker if t["Status"].strip().lower() == "fail"]
    summary = (
        f"This audit recorded {len(findings)} findings: "
        f"{counts['critical']} critical, {counts['high']} high, {counts['medium']} medium, {counts['low']} low. "
        f"{len(failed)} tracker tests failed and {len(held)} passed as verified secure. "
        "Findings below carry a reproduction someone else can run; suspects were judged and dropped per safety rules."
    )
    el.append(Paragraph(summary, body))

    if findings:
        el.append(Spacer(1, 4 * mm))
        el.append(
            Paragraph(
                "Risk at a glance",
                ParagraphStyle("H3", parent=h2, fontSize=11.5, spaceBefore=8, spaceAfter=4),
            )
        )
        rows = [["Issue", "Severity", "Status"]] + [
            [
                esc(f["title"][:72]),
                Paragraph(f["severity"].upper(), sev_p.get(f["severity"].lower(), body)),
                esc(f["status"] or "open"),
            ]
            for f in findings
        ]
        t = Table(rows, colWidths=[104 * mm, 22 * mm, 30 * mm], repeatRows=1)
        t.setStyle(
            TableStyle(
                [
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E5E7EB")),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F3F4F6")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )
        el.append(t)

    # --- what held up ---
    if held:
        el.append(Spacer(1, 5 * mm))
        el.append(Paragraph("2. Verified secure", h2))
        el.append(
            Paragraph(
                "These controls were tested and held. They bound the blast radius of every finding above.",
                body,
            )
        )
        rows = [["Control", "Tool", "Evidence"]] + [
            [esc(t["Test"]), esc(t["Tool"]), esc((t["Evidence"] or "-")[:90])] for t in held
        ]
        t = Table(rows, colWidths=[52 * mm, 40 * mm, 64 * mm], repeatRows=1)
        t.setStyle(
            TableStyle(
                [
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E5E7EB")),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F3F4F6")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]
            )
        )
        el.append(t)

    # --- findings ---
    el.append(PageBreak())
    el.append(Paragraph(f"3. Findings ({len(findings)})", h2))
    if not findings:
        el.append(Paragraph("No findings recorded in this run.", body))
    for f in findings:
        block = [
            Paragraph(
                f"{esc(f['id'])} &nbsp; {esc(f['title'])}",
                ParagraphStyle("FH", parent=h2, fontSize=12, spaceBefore=10, spaceAfter=2),
            ),
            Paragraph(f"asset: {esc(f['asset'] or '-')} &nbsp;·&nbsp; severity: ", body),
        ]
        block[-1] = Paragraph(
            f"asset: {esc(f['asset'] or '-')} · severity: "
            f"<font color='{SEV_COLOR.get(f['severity'].lower(), colors.black).hexval()}'>{esc(f['severity'].upper())}</font>"
            + (f" · CVSS {esc(f['cvss'])}" if f["cvss"] else "")
            + (f" · OWASP {esc(f['owasp_2025'])}" if f["owasp_2025"] else "")
            + (f" · LLM {esc(f['owasp_llm'])}" if f["owasp_llm"] else ""),
            body,
        )
        if f["reproduction"]:
            block.append(Paragraph("<b>Reproduction.</b> " + esc(f["reproduction"]), body))
        if f["evidence"]:
            block.append(Paragraph("<b>Evidence.</b> " + esc(f["evidence"]), body))
        if f["fix"]:
            block.append(Paragraph("<b>Remediation.</b> " + esc(f["fix"]), body))
        if f["owner"]:
            block.append(
                Paragraph(
                    "<b>Owner.</b> " + esc(f["owner"]) + " · status: " + esc(f["status"] or "open"), small
                )
            )
        el.append(KeepTogether(block))

    # --- remediation ladder ---
    el.append(PageBreak())
    el.append(Paragraph("4. Remediation roadmap", h2))
    ladder = [
        ("P0 - this week", ["critical", "high"], "exploit-ready without a special setup; fix first"),
        ("P1 - this month", ["medium"], "config-fixable items a scanner would catch next time"),
        ("P2 - the quarter", ["low"], "hardening that raises attacker cost"),
    ]
    for label, sevs, hint in ladder:
        group = [f for f in findings if f["severity"].lower() in sevs]
        el.append(
            Paragraph(
                f"{label} ({len(group)})",
                ParagraphStyle("L", parent=h2, fontSize=12, spaceBefore=10, spaceAfter=3),
            )
        )
        el.append(Paragraph(hint, small))
        if group:
            for f in group:
                el.append(
                    Paragraph(
                        f"• {esc(f['id'])} {esc(f['title'])} — {esc(f['fix'] or 'fix per finding')[:140]}",
                        body,
                    )
                )
        else:
            el.append(Paragraph("nothing in this rung", small))

    el.append(Spacer(1, 8 * mm))
    el.append(
        Paragraph(
            "Every claim above is reproducible from the tracker and findings register in this run folder. "
            + CONFIDENTIAL,
            small,
        )
    )

    doc.build(el, onFirstPage=footer, onLaterPages=footer)
    keep_private(folder)
    return folder / "report.pdf"


def keep_private(folder):
    """Adds the run folder to the repo's local exclude list, so the report never lands in a
    commit. The exclude file is local to this checkout; nothing tracked changes. Outside a git
    repo there is nothing to do. Prints the rule that was added."""
    try:
        rel = subprocess.run(
            ["git", "-C", str(folder), "rev-parse", "--show-prefix"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        # --git-path prints a path relative to where git ran, so ask for the absolute one
        exclude = Path(
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(folder),
                    "rev-parse",
                    "--path-format=absolute",
                    "--git-path",
                    "info/exclude",
                ],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
        )
    except (subprocess.CalledProcessError, FileNotFoundError, OSError):
        return None
    rule = "/" + rel.strip("/")  # the prefix already ends with the run folder
    text = exclude.read_text() if exclude.exists() else ""
    if rule not in text.splitlines():
        exclude.parent.mkdir(parents=True, exist_ok=True)
        exclude.write_text(text + ("\n" if text and not text.endswith("\n") else "") + rule + "\n")
        print(f"kept private: {rule} added to {exclude}")
    return exclude


def self_test():
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        run = Path(d) / "01-demo"
        run.mkdir()
        (run / "tracker.csv").write_text(
            "Test,Category,Tool,Status,Severity,Owner,Last run,Evidence\n"
            'JWT forgery,Auth,manual,pass,-,audit,,"signed tokens rejected"\n'
            "Cookie flags,Dynamic,curl,fail,medium,audit,,21 cookies\n"
        )
        (run / "02-findings.csv").write_text(
            "id,title,asset,severity,cvss,owasp_2025,owasp_llm,reproduction,evidence,fix,owner,status\n"
            'F-01,Demo open registration,api.example,"HIGH",7.5,A07,,"POST /register with no session returns a key","captured pair","require session; allowlist redirects",web,open\n'
            'F-02,Demo weak TLS,edge,"LOW",3.1,A02,,"nmap shows TLS 1.0 accepted","scan output","modern policy",ops,open\n'
        )
        out = build(run, "01 - Demo")
        raw = out.read_bytes()
        assert out.exists() and raw[:5] == b"%PDF-", "a PDF came out"
        assert len(raw) > 4000, "the PDF is not empty"
        assert keep_private(run) is None, "outside a git repo there is nothing to exclude"
        # run-title helper
        assert run_title(Path("07-member-portal")) == "07 - Member portal"

        # inside a git repo the run folder is excluded locally, and git agrees it is ignored
        repo = Path(d) / "repo"
        (repo / "security-audit").mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        run2 = repo / "security-audit" / "02-demo"
        run2.mkdir()
        (run2 / "tracker.csv").write_text("Test,Status\nnmap,pass\n")
        build(run2, "02 - Demo")
        check = subprocess.run(
            ["git", "-C", str(repo), "check-ignore", "-q", "security-audit/02-demo/report.pdf"], check=False
        )
        assert check.returncode == 0, "git must ignore the report"
        build(run2, "02 - Demo")  # a second run adds the rule once, never twice
        assert (repo / ".git" / "info" / "exclude").read_text().count("02-demo") == 1
    print("self-test ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif len(a) >= 2 and a[1] == "--title":
        print(build(a[0], title=a[2]))
    elif len(a) == 1:
        print(build(a[0]))
    else:
        sys.exit("usage: report.py FOLDER [--title TEXT] | report.py --self-test")
