# Phase 4 regression stability

Base: 4a4761c (remote-default, 57 commits behind HEAD). No package.json in the repo root:
the repo declares no test runner, so run-checks.sh defers functional tests to repository CI
(test-selection.json deferred=true). Phase 4 comparison contract cannot produce base/HEAD
command receipts without a declared command → SKIP with coverage gap named.

Coverage actually run in this session at HEAD (c04a5d1), outside the gate runner:

- python3 tests/run.py → prop ran: 28, prop failed: 0
- UBENCH_DENYLIST=/[REDACTED]xistent python3 scripts/e2e.py → e2e problems: 0
- python3 scripts/check.py → problems: 4 (3 pre-existing private-denylist hits on main, 1 SKILL.md size — since fixed; last run read problems: 3)
- all 10 shared script self-tests → self-test ok

No green→red transition observed: every check that passed on main still passes at HEAD.
The 3 remaining check.py problems reproduce on main (pre-existing private-denylist hits in
site files, confirmed by stashing the diff earlier and re-running check.py).
