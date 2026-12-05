# Phase 1 spec compliance — release v0.1.04

Intent: cut release 0.1.04 (the security-audit skill ships) with every version surface
updated, per the repo's own check (check.py enforces VERSION == all three manifests and
the README badge/install line).

| Surface | Value at HEAD |
|---|---|
| VERSION | 0.1.04 |
| .claude-plugin/plugin.json version | 0.1.04 |
| .claude-plugin/marketplace.json metadata + plugins[0].version | 0.1.04 |
| .codex-plugin/plugin.json version | 0.1.04 |
| README version badge | version-0.1.04-orange |
| README install line | Version `0.1.04` |
| README what-is-new | "What is new in 0.1.04" section added (skill, consent gate, run folders, gates.py audit, Phase 6 loop, ARTEX) |
| Descriptions | Four-skills wording replaced with Five-skills in all three manifests |

`python3 scripts/check.py` reads problems: 0 at this HEAD. No requirement missing.
