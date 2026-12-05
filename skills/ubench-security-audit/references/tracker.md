# Findings and the tracker

One finding, one row. Every finding carries a CVSS 3.1 base score, its OWASP Top 10 2025
category (A01-A10) and, when the product ships an AI agent, an OWASP LLM Top 10 entry.

## The findings register

`02-findings.csv`, written only by `python3 $S/audit.py finding FOLDER ...`:

| Column | Holds |
|---|---|
| `id` | `F001`, owned by the script |
| `title` | what is weak, one line |
| `asset` | the exact repo, host or endpoint |
| `severity` | critical / high / medium / low |
| `cvss` | CVSS 3.1 base score, e.g. `9.1` |
| `owasp_2025` | A01-A10, e.g. `A01:2025 Broken Access Control` |
| `owasp_llm` | LLM entry when relevant, else empty |
| `reproduction` | steps someone else can run, least-invasive |
| `evidence` | `file:line` or response reference, never a secret value |
| `fix` | the smallest fix; a diff when a diff is honest |
| `owner` | who fixes it |
| `status` | `suspected` / `reproduced` / `reported` |

A suspect is not a finding: until a reproduction someone else can run exists, it stays a
suspect. Evidence redacts every secret and PII value; the place, never the value. A leaked
key is reported for the owner to rotate. This skill never rotates one.

## The tracker

`tracker.csv`, pre-filled at `audit.py new` with the owner's current results: VAPT pass, cookie
flags fail on 21 cookies, 2 critical XSS and 4 stored-XSS warnings warn, OWASP cookie fail,
the rest `not run`. Columns: Test | Category | Tool | Status (not run / pass / warn / fail) |
Severity | Owner | Last run | Evidence. Set rows only by
`python3 $S/audit.py set TRACKER 'TEST NAME' status=.. evidence=..`, so a status cannot drift
by hand. A seeded row re-verified and still failing is not a new finding: it is the same root
cause, reported once.

## The run folder

`security-audit/NN-slug/` holds everything one audit produced:

```
security-audit/01-checkout/
├── 00-scope.md          in-scope, out-of-scope, tools installed
├── 01-attack-surface.md threat model, surface map
├── 02-findings.csv      the findings register
├── 03-executive-summary.md
├── 04-remediation.md    owner, effort, fix per finding
├── 05-re-test.md        the check that closes each finding
├── tracker.csv          the test tracker
├── .model-consent       consent.py's record of the model answer
└── .model-shown         how many times the disclosure was shown
```

Numbered folders accumulate across runs, so run 02 can diff against run 01: same finding
still open, fixed since, or newly found this run.

## The score

`gates.py audit FOLDER` counts missing deliverables, findings without reproduction or
severity, and tracker rows without status. Init the climb on `00-scope.md` as the lock:

```sh
python3 $S/climb.py init audit-SLUG --goal "..." \
  --check "python3 $S/gates.py audit FOLDER" \
  --score "audit problems: (\d+)" --direction min --target 0 \
  --lock FOLDER/00-scope.md
```

Each re-verified known finding and each completed deliverable is one `climb.py try`. Done
when `climb.py status audit-SLUG` prints `PROVEN`; quote it in the report.
