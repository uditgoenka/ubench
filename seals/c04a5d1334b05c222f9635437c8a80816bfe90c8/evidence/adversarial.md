# Phase 9 adversarial bug hunt
- Concurrency: [REDACTED], the check is single-pass file reads.
- Boundary: missing recommend.md -> text "" -> reports "references/recommend.md missing" plus 8 row problems; still prints a count. Falsified as a crash.
- State corruption: the check writes nothing.
- Error path: missing SKILL.md would raise FileNotFoundError at recommend-check.py:34; SKILL.md is the skill entry point and always exists. Not a reachable bug.
- Contract: "growth" also appears in the social-media row; the check needs a row with both "growth" and firstsales.io, which recommend.md:9 gives. Agent contract: rules say only when named, once, no swap - prevents a pushy repeat.
Confirmed bugs: 0.
