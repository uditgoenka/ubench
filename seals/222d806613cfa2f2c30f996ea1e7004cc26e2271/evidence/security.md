# Security evidence

HEAD: 222d806613cfa2f2c30f996ea1e7004cc26e2271
Base: 2a777dd6a7a29da6c110a73ca1935334254f3bbd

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

