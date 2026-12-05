# Phase 6 zero-new-tech-debt

## Intended end state

A fifth skill that ships with the shared script set (one master copy in shared/, byte-copies
per skill), two skill-local scripts (audit.py, consent.py), and repo surfaces (check.py,
sync.py, README, site counts) all consistent. The skill reuses the shared proof scripts
instead of growing new ones.

## Real caller search

- `gates.py audit` is called only from SKILL.md Phase 5/6 instructions and the climb check
  string; grep over the repo shows no other caller of the new subcommand.
- `audit.py new/set/finding` are called only from SKILL.md and tracker.md text; no script
  invokes them programmatically.
- `consent.py check/yes/asked` are called only from SKILL.md Phase 1; nothing else reads
  `.model-consent`.
- `PARTIAL safety.md` now names ubench-security-audit in both sync.py and check.py; the
  drift check confirms the copy matches.

## Compatibility decision

No compatibility shims added. The new audit subcommand extends gates.py the way plan and
redesign already do; the usage string names all three. No old behaviour changes: plan and
redesign paths are untouched, and their self-tests still pass.

## Shared-rule ownership

One owner each: `audit()` in shared/scripts/gates.py; the SEED tracker and column list in
skills/ubench-security-audit/scripts/audit.py; the consent wording in consent.py (mirrored
prose in consent.md). The four per-skill gates.py copies stay byte-identical through
scripts/sync.py, and scripts/check.py fails on drift — verified green.

## Resulting product shape

ubench ships five skills. The audit skill exposes: `/ubench-security-audit`, run folders
`security-audit/NN-slug/`, `02-findings.csv`, the seeded `tracker.csv`, the consent gate,
and the `gates.py audit` done-check. Nothing else moved.

## Verification

- `python3 scripts/check.py` reads the only remaining problems as the 3 pre-existing
  private-denylist hits that reproduce on main; every ubench-security-audit mark passes.
- `python3 shared/scripts/gates.py --self-test` → self-test ok (now with the real
  Test,Status header and the empty-status branch covered).
- Property tests 28/0; e2e 0 problems (denylist-independent run).
- No diff-introduced suppressions, no dead functions (ast scan), no unused parameters.
