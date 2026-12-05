# Security evidence

HEAD: c04a5d1334b05c222f9635437c8a80816bfe90c8
Base: 4a4761c3b57e7353955a4da8926690b9e4798eff

## Scanner receipts (written by security-scan.sh)

### Versions

- gitleaks: gitleaks version 8.30.1
- semgrep: 1.180.0
- osv-scanner: osv-scanner version: 2.7.0
- trivy: Version: 0.76.0

### Verdicts

```
  ✓ gitleaks (secrets): clean
  ✓ semgrep (SAST): clean
  ✓ osv-scanner (deps): clean
  ✓ trivy fs: clean
  ✓ offline trust: no new blocking findings; runtime/signing coverage still requires Phase 8 evidence
  · osv: 0 new, 0 inherited from base (report-only)
  · trivy: 0 new, 0 inherited from base (report-only)
```

## Judgment

This diff adds documentation (SKILL.md, references), two small Python scripts
(audit.py: csv bookkeeping, consent.py: a marker file), the gates.py audit() subcommand
(reads csv, appends problem strings), and count/mark updates in check.py, sync.py, README
and the site. No new network calls, no new subprocess of user input, no crypto, no auth
changes, no secrets handling beyond the pre-existing scan.py patterns the skill copies.

STRIDE walk over the changed surface:

- Spoofing/Tampering: consent.py writes a marker file inside the run folder; a local
  attacker with write access to the folder already controls the audit. No new trust
  boundary. audit.py writes csv files inside the run folder; same.
- Repudiation: nothing new.
- Information disclosure: consent.py and audit.py print paths, never secret values; the
  skill text mandates redaction. The disclosure string is public marketing copy.
- DoS: audit.py new() computes max over run-folder names; bounded by the folder count.
- Elevation of privilege: [REDACTED]; scripts run with the user's own rights and ask before
  replacing existing tools.

Trust controls: no new runtime, no new signed artifacts, no client-side trust decisions.
The diff ships no TLS, no certificate pinning, no signing. Controls 2/3/6 are N/A for a
docs+cli diff. The one inherited review hit (tls-verification-disabled in
site/app/data/specimens.json) is a site specimen fixture that reproduces on main; it is
inherited, report-only.

Ten trust controls walked per references/cryptography-and-trust.md; nothing applicable
changed in this diff. OWASP: the diff introduces no web surface. Red-team angle: the
consent gate could be silenced by a pre-existing .model-consent marker, but the marker is
per-run-folder by design and the run folder is created by audit.py new() — an attacker who
can pre-plant it already owns the workspace.

Verdict: no new Critical/High exposure. Applicable coverage complete. PASS.

