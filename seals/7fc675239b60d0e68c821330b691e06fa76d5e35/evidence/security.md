# Security evidence

HEAD: 7fc675239b60d0e68c821330b691e06fa76d5e35
Base: 44c51c564765ed36919cbcfa4dc3f5e01beaac87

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

