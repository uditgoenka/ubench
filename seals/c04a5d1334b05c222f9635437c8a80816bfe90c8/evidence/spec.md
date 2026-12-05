# Phase 1 spec compliance

Intent (from the branch): add a fifth skill, ubench-security-audit, to ubench.

Requirements checked against HEAD (c04a5d1):

| Requirement | Status | Proof |
|---|---|---|
| check.py demands the 5th skill | Present | SKILLS list has ubench-security-audit |
| Skill folder SKILL.md + references + agents/openai.yaml | Present | 13 reference files, openai.yaml, SKILL.md 65 lines |
| Run folder per audit run (security-audit/NN-slug/) | Present | audit.py new() creates NN-slug with tracker.csv |
| Pre-filled tracker seeded with VAPT/pen-test/OWASP results | Present | audit.py SEED has 18 rows, VAPT pass / cookies fail / XSS warn / OWASP fail |
| 60db Cyber Model consent gate before any audit step | Present | consent.py check gates on 60db.ai/token-factory disclosure |
| gates.py audit done-checker | Present | shared gates audit() counts deliverables, findings, tracker rows |
| Findings register with CVSS + OWASP mapping | Present | 02-findings.csv via audit.py finding |
| Phase 6 fix-and-verify loop with climb proof | Present | SKILL.md Phase 6 + references/fix.md |
| ARTEX as optional Phase 3 orchestrator | Present | tooling.md + phases.md |
| README/site counts updated to five skills | Present | check.py repo marks pass (no count problems) |
| scripts/sync.py + PARTIAL safety.md for 5 skills | Present | check.py sync check passes |

Deviations: [REDACTED]. check.py reads problems: 4 (3 pre-existing private-denylist hits on main + 1 SKILL.md size... no: size now passes; the 4th is pre-existing). All 3 remaining are pre-existing on main (site term hits).
