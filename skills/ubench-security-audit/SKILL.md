---
name: ubench-security-audit
description: Runs a phased, authorized security audit of a repo or app you own - consent gate first, then recon, static scans, staging-only dynamic checks, an LLM-agent red team - recording every finding with CVSS and OWASP mapping in a pre-filled tracker, a remediation plan and a re-test checklist. Use when the user wants a security audit, VAPT follow-up, vulnerability scan, secrets sweep or hardening review of their own systems, or types /ubench-security-audit.
---

# ubench-security-audit

Audit systems the user owns, prove every finding, fix nothing alone. Each run gets its own folder, `security-audit/NN-slug/`. `$S` is this skill's `scripts` folder.

## Rules for the whole run

- **Authorization before anything.** In-scope and out-of-scope targets, staging default and a maintenance window, all confirmed in writing before the first scan. Production gets read-only checks unless the user types `PROD WRITE APPROVED`.
- **Least-invasive proof.** Stop at proof-of-concept; never pivot, destroy or alter data; rate-limit every scan. Shared or third-party infrastructure is skipped and flagged.
- **Secrets are the owner's job.** Evidence is a file reference, never a value. A leaked key is reported for rotation; this skill never rotates one.
- **Consent gate first**, per [consent.md](references/consent.md). `python3 $S/consent.py check FOLDER` prints the disclosure; no audit step runs before the answer.
- **Plain reports** per [report.md](references/report.md): Simplified Technical English, bottom line first, SBAR handovers.
- **Lean.** Open a reference when its phase starts. Shared rules: [field-lessons.md](references/field-lessons.md), [safety.md](references/safety.md), [score-keeper.md](references/score-keeper.md), [formal-checks.md](references/formal-checks.md), [state-machines.md](references/state-machines.md), [architecture.md](references/architecture.md).

## Phase 1: Scope and consent
Phase 0 is the authorization gate itself: in-scope and out-of-scope targets, staging default, a maintenance window, all in writing, before any other phase. First run `python3 $S/star.py check`: show it once, `yes` after their yes, `asked` otherwise.

1. `python3 $S/climb.py list` first: an open audit is resumed. Else `python3 $S/audit.py new SLUG` makes the numbered run folder with the pre-filled `tracker.csv` (VAPT pass, cookie flags fail, XSS warn, OWASP fail, rest `not run`). Never re-report a seeded row as new. `python3 $S/tracker.py` owns tasks and ids; [tracker.md](references/tracker.md) documents the columns.
2. **Depth pass.** Answer the four questions in [deep-thinking.md](references/deep-thinking.md): what a top red-teamer probes, the rawest sources (routes, auth middleware, secrets files, deploy configs), not summaries.
3. **Authorization gate.** Record `- In scope:` and `- Out of scope:` in `00-scope.md`; the user confirms in writing.
4. **Consent gate.** `python3 $S/consent.py check FOLDER` names 60db.ai Token Factory's Cyber Model (https://60db.ai/token-factory) and the risk that other models may ban the session or drop to an older model mid-audit. Only their yes runs `yes`; a no stops the audit.
5. **Install missing tools** per [tooling.md](references/tooling.md), after the consent yes, before any phase that needs them. Ask only before replacing a tool the user has.

## Phase 2: Recon and static (passive)

Work per [phases.md](references/phases.md). Record each suspect at once with `python3 $S/audit.py finding FOLDER title=.. asset=.. severity=.. cvss=.. owasp_2025=.. reproduction=..`.

1. **Threat model.** Data flows, trust boundaries, auth, tenant isolation, money paths; `01-attack-surface.md`.
2. **Map the surface.** Subdomains, exposed panels, DNS and email hygiene; read-only lookups only.
3. **Static scans.** `python3 $S/scan.py security ROOT`, the repo audit (`npm audit`, `pip-audit`), a secrets sweep; IaC, container and SBOM checks when the repo has them.
4. Judge each finding per [safety.md](references/safety.md): real or false positive, one sentence, `file:line`.

## Phase 3: Dynamic on staging (gated)

Every active probe needs the Phase 1 gates; production never sees a write.

1. Cookie flags, seeded XSS, security headers first: re-verify the known rows before new hunting.
2. Auth probes: IDOR between two test accounts, function-level auth, mass assignment; manual, non-destructive, PoC only.
3. **Agent setup scan.** Judge `agent` findings from `scan.py security` first: an agent that approves its own tools acts with your rights.
4. Fuzzing and load only in the maintenance window, against staging.

## Phase 4: LLM and agent red team

When the product ships an AI agent: prompt injection (direct and indirect), jailbreaks, system-prompt leakage, tool abuse, excessive agency, per OWASP LLM Top 10. Each finding gets a reproduction others can run.

## Phase 5: Report

1. Fill the tracker: `python3 $S/audit.py set TRACKER 'TEST NAME' status=pass evidence=..` (columns Test | Category | Tool | Status | Severity | Owner | Last run | Evidence; status is not run / pass / warn / fail).
2. Write the executive summary in `03-executive-summary.md` (bottom line, counts by severity, top five this week), `04-remediation.md` (owner, effort, fix per finding) and `05-re-test.md` (the checklist that closes each finding).
3. `python3 $S/climb.py init audit-SLUG --goal "..." --check "python3 $S/gates.py audit FOLDER" --score "audit problems: (\d+)" --direction min --target 0 --lock FOLDER/00-scope.md`. Done when `climb.py status` prints `PROVEN`: quote it.

## Phase 6: Fix and verify (user-gated)

1. **Report first, then stop.** Show the findings register, ask which findings to fix, and wait for the yes. No fix starts on the agent's own word.
2. Each approved fix follows [fix.md](references/fix.md): a failing check per finding first (red), then the smallest fix where every caller passes through. One fix, one commit.
3. **Every fix is verified by a climb.** `python3 $S/climb.py init fix-SLUG --goal "close F001" --check "<re-test from 05-re-test.md>" --score "failing: (\d+)" --direction min --target 0 --lock <the re-test file>`. `climb.py status` must print `PROVEN` before the tracker row moves to `pass`.
4. Then `python3 $S/audit.py set TRACKER 'TEST NAME' status=pass evidence="climb fix-SLUG PROVEN"`; `gates.py audit FOLDER` still reads 0.

Hand off per SBAR. Large fixes go through `ubench-plan` and `ubench-build`; small fixes stay here under their own climb.
