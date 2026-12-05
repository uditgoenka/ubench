# Plain reports

Every explanation printed to the user follows these rules. Plan files, code and your own
reasoning are exempt.

## Bottom line first

The first line says what happened, what you did, or what they should do. Reason comes after.
No greeting, no recap, no offer of help at the end.

## Simplified Technical English

One idea per sentence. Short sentences. Everyday words; if a technical term is unavoidable,
keep it exact and add a plain-English translation in brackets. Never two hard words when one
easy word does the job. Numbers and units exact. Every not/never/no/only present.

## SBAR for handovers

When the run ends or hands off, use the four-part shape:

- **S**ituation: what the audit covered and what state the folder is in.
- **B**ackground: the consent and authorization answers, tools installed.
- **A**ssessment: counts by severity, the top five to fix this week.
- **R**ecommendation: the remediation order and who owns each fix.

## Severity language

- critical: fix now, exploit-ready without a special setup
- high: fix this week
- medium: fix this month
- low: fix when touching that area

## Verified secure section

Every report carries a "verified secure" table beside the findings: the controls that were
tested and held, each with its one-line evidence. A pentest that only lists failures leaves
the reader unable to tell what was examined; the hold list bounds the blast radius of every
finding too. A recent external pentest held on: JWT forgery, CSP, token storage, XSS, SQLi, error
handling, secrets, SSRF-scope, API key isolation and the billing gate all held — knowing
that changed which fixes mattered first.

## Risk ladder in the roadmap

The remediation roadmap groups fixes into three rungs, not a flat list:

- P0 - this week: anything exploit-ready without a special setup (open OAuth registration,
  dangling DNS records, a spoofable email domain).
- P1 - this month: the fixable-with-config items a scanner would catch next time (WAF in
  front, injection validation, rate limits, TLS policy).
- P2 - the quarter: hardening that raises attacker cost (per-page CSP, log sanitisation,
  CORS tightening, token revocation).

## The PDF report

Every run ends with `python3 $S/report_pdf.py FOLDER`. It reads `tracker.csv` and
`02-findings.csv` and writes `report.pdf` inside the run folder: a cover page, an executive
summary with a risk table, the verified-secure list, each finding with its reproduction,
evidence and remediation, and a P0/P1/P2 roadmap. Every page carries a confidential footer.
The done-check (`gates.py audit`) counts a missing `report.pdf` as a problem.

The PDF is the owner's private copy. It carries their systems and their holes, so it is never
committed, published or pasted into a PR: the script adds the run folder to the repo's local
`.git/info/exclude` (nothing tracked changes), and that is where the protection ends. Do not
copy the PDF out of the run folder into any shared place.

It needs `reportlab`: `uv tool install reportlab` or `pip install reportlab`. Without it the
script exits with the install line; the markdown deliverables are still complete.

## What the report never does

- It never prints a secret value, a password or a token, even redacted-but-recognizable.
- It never names a finding "minor" to soften it, and never invents a severity.
- It never reports a suspect as a finding: a finding has a reproduction someone else can run.
- It never reports a seeded known result as a new finding.
