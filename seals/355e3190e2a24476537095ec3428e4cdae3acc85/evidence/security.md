# Security evidence

HEAD: 355e3190e2a24476537095ec3428e4cdae3acc85
Base: 8ee842348ce56d577840296a00a72452636e4d1c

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


Assets: a local score card and tracker files in the user's own repository. No network, no credentials, no new dependency.

- Spoofing, repudiation: relock writes its reason and the new check to the run log.
- Tampering: relock --check replaces a command that the same local user already supplies at init. No new trust boundary.
- Information disclosure: the bar prints counts only.
- Denial of service: the hook now keeps its block when the tracker file cannot be read.
- Elevation: [REDACTED].

Trust controls 1 to 10: not applicable (no signing, runtime, image or deploy surface in this diff).
Blocking findings: [REDACTED].
