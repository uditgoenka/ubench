# Tooling: install what is missing

After the consent yes and before any phase that needs a tool, check for it and install it.
The package manager the repo already uses is the one that installs. It asks only before
replacing a tool the user already has.

## Check, then install

```sh
command -v tool || install-with-the-repo-package-manager
```

| Need | Check | Install (macOS/Linux) |
|---|---|---|
| SAST | `command -v semgrep` | `uv tool install semgrep` or `pip install semgrep` |
| SCA | `command -v npm` / `pip-audit` / `cargo audit` | repo's own: `npm ci`, `pip install pip-audit`, `cargo install cargo-audit` |
| Secrets | `command -v gitleaks` | `brew install gitleaks` |
| IaC / containers / SBOM | `command -v trivy` | `brew install trivy` |
| DAST | `command -v zap-baseline.py` | skip if heavy; `scan.py security` covers source-level |
| Network | `command -v nmap` | `brew install nmap` |
| TLS | `command -v testssl.sh` | `brew install testssl.sh` |
| Cloud posture | `command -v prowler` | `pip install prowler` (read-only mode) |
| PDF report | `python3 -c 'import reportlab'` | `uv tool install reportlab` or `pip install reportlab` |
| Autonomous pen-test | `command -v artex` | [ARTEX](https://github.com/BaaRai/ARTEX), self-hosted, AGPL-3.0; optional orchestrator for Phase 3 |

## Rules

- **After the consent yes.** Nothing installs before the user confirms the model disclosure.
- **Free and open-source only.** No audit phase requires a paid or licensed tool. When a paid
  scanner is named (Nessus, Acunetix, Burp Pro), its free stand-in runs instead (OpenVAS, ZAP,
  `zap-baseline.py`) and the paid one is a report mention, never a gate. An install that ends
  at a license wall counts as a missing tool: the phase runs with the stand-in and the tracker
  row says so in Evidence.
- **The repo's manager, not a new one.** A Python repo gets `pip`/`uv`, a Node repo gets
  `npm`/`pnpm`, a Rust repo gets `cargo`. One new package manager is one more supply-chain
  surface; do not add it for a scanner.
- **Record what you installed** in `00-scope.md` under `## Tools`, so the next run knows.
- **Never run an interpreter or build tool from inside a downloaded directory.** Install
  through the package manager; run the installed binary.
- **A missing tool is not a skipped phase.** Per formal-checks.md a failed
  install keeps the gate open: report the blocker, do the phase with what is installed, and
  mark the tracker row `warn` with the reason in Evidence.
