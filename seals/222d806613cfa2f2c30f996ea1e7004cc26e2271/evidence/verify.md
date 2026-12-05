# Phase 11 final fresh verification

At unchanged HEAD c04a5d1 (feature branch feat/security-audit), commands re-run this phase:

- `python3 scripts/check.py` → problems: 3 — all three are the pre-existing private-denylist
  hits (site/app/example/sections.ts preprgate comment; site/checks/dataset-license.sh and
  site/gen-dates.mjs page.tsx filenames) that reproduce on clean main (verified by stashing
  the diff and re-running). No diff-introduced problem remains; SKILL.md size passes at
  6493 bytes under the 6500 cap.
- `python3 shared/scripts/gates.py --self-test` → self-test ok (audit gate included)
- `python3 skills/ubench-security-audit/scripts/audit.py --self-test` → self-test ok
- `python3 skills/ubench-security-audit/scripts/consent.py --self-test` → self-test ok
- `python3 tests/run.py` → prop ran: 28, prop failed: 0
- `UBENCH_DENYLIST=/[REDACTED]xistent python3 scripts/e2e.py` → e2e problems: 0
- `bash ~/.claude/skills/preprgate/scripts/run-checks.sh` → all deterministic checks passed, exit 0

The .gitignore hit seen mid-phase was a stray uncommitted edit from smoke tests, removed;
the committed .gitignore is unchanged from main.
