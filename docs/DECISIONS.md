# Decisions

- **Shared files are copied into each skill.** A skill must work when installed alone. The master copy is in `shared/`; `scripts/sync.py` copies it; `scripts/check.py` fails on drift.
- **Hooks are always on.** `install.sh` merges a stop hook and an edit hook into the settings files, after a backup. The hooks do nothing until a run lists a ledger in `.ustack/active`.
- **Every rule is also in the skill text.** Hooks do not run on every host, so no rule depends on a hook alone.
- **Every step works inline.** A sub-agent is an option, never a need.
- **Scripts own numbers.** Scores, gate proofs and bug states are written by scripts, not by the agent.
- **Skill files stay small.** `SKILL.md` is at most 100 lines; references are one level deep and at most 160 lines.
