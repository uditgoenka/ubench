<div align="center">

# ustack

**Plan it. Build it. Hunt the bugs. With proof at every step.**

Four skills for Claude Code and Codex. Each one runs a whole job from start to finish.

![Version](https://img.shields.io/badge/version-0.1.0-orange) ![Skills](https://img.shields.io/badge/skills-4-blue) ![License](https://img.shields.io/badge/license-MIT-green) ![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%7C%20Codex-black)

<sub>Sponsored</sub><br>
<a href="https://60db.ai/token-factory"><img src="assets/60db-token-factory-banner.svg" alt="60dB Token Factory: unlimited tokens, one flat price, no token metering" width="830"></a>

*A script owns every number. The agent never grades its own work.*

[Install](#install) · [The four skills](#the-four-skills) · [How proof works](#how-proof-works) · [Layout](#layout)

</div>

---

```
 idea ──▶ /ustack-plan ──▶ ustack-plan/01-name/ ──▶ /ustack-build ──▶ proven code
            discover          brief, decisions,        orient, slices,
            grill + design    architecture, state      prove, clean,
            verify            machines, stories,       review, finish
                              gates, Tasks.md

 repo ──▶ /ustack-bug-hunter ──▶ ustack-bug-hunter/01-name/ ──▶ fixed, with proof
            map, hunt, reproduce,    Tasks.md, bugs.csv,
            deep checks, fix, loop   handoff.md

 repo ──▶ /ustack-convert ──▶ ustack-plan/01-name/architecture-redesign/ ──▶ /ustack-plan ──▶ /ustack-build
            evaluate, ask,        inventory, core issues, patterns,
            plan, ask, build      before and after, kill list, roadmap
```

## Install

```sh
git clone https://github.com/uditgoenka/ustack && cd ustack && ./install.sh
```

This copies the skills to `~/.claude/skills` and `~/.codex/skills` and adds two hooks. Your settings files are backed up first. Remove everything with `./install.sh uninstall`.

## The four skills

| skill | phases | what you get |
|---|---|---|
| `/ustack-plan` | 1 Discover · 2 Grill and design · 3 Verify and hand off | A numbered plan folder: brief, decisions, glossary, architecture with a checked boundary table, explicit state machines, user stories, decision records, solution, test plan, `Tasks.md`, `GATES.md` |
| `/ustack-build` | 1 Orient · 2 Build slices · 3 Prove · 4 Clean · 5 Review · 6 Finish | Code built test-first in vertical slices, with a locked score at target, every gate met, property tests, model checks and mutation runs |
| `/ustack-bug-hunter` | 1 Scope and map · 2 Hunt · 3 Reproduce · 4 Deep checks · 5 Fix · 6 Record and loop | A bug tracker where every bug has a reproduction, and every fix has a cause, a proof and a prevention rule |
| `/ustack-convert` | 1 Evaluate · 2 Plan · 3 Build | A whole codebase moved to a sound structure: measured inventory, core issues by root cause, a pattern mix chosen from a catalog of 32, a before and after with a checked boundary table, a kill list, then a plan and a build. It asks before each phase and aims for up to 50% less code in the same language |

## How proof works

Eight small scripts ship inside each skill. They need only Python 3 and git. When a tool a skill names is missing (`oxlint`, `oxfmt`, `tsrs`, `fast-check` and the like) and it supports your language, the skill installs it by itself, with the package manager your repo already uses. It asks only before it replaces a tool you already have.

| script | job |
|---|---|
| `climb.py` | Keeps the score across all four skills (17 of the 18 phases; the hunt phase only collects suspects, so it has no number yet). Locks the check, keeps a win, undoes a loss, says `STUCK` after three losses. A new finding is a new locked test, so the score goes up first. |
| `gates.py` | The done ledger. Runs each gate and writes the proof line itself. |
| `tracker.py` | Makes run folders. Tracks tasks and bugs. A bug cannot be "fixed" without proof fields. |
| `machine.py` | Checks state tables for holes and writes a starter model for the model checker. |
| `arch.py` | Checks the layer table against the real imports. |
| `scan.py` | Reads touched files for hard-to-read shape, and the whole repo for known security holes, leaked keys and unsafe agent setups. |
| `ui.py` | Scores screen source out of 100, twice: React health (`react`) and a generated look (`slop`). Standard library only. |
| `hook.py` | Stops a turn from ending while gates are open, and blocks edits to a locked check. |

The hooks stay silent until a run lists its ledger in `.ustack/active`.

## What is built in

- Architecture chosen from the forces: layered, modular monolith, domain-driven design, ports and adapters, event-driven, microservices, serverless. Then checked by a script.
- No implicit state machines: every stateful thing gets a table, one owner function, and tests that run in enforce.
- Test first, always: red, green, refactor, in vertical slices.
- Formal checks by default: property tests, TLA+ model checks with `everystate`, mutation testing.
- One locked score per run: the plan has one (`plan problems`), the build has one, and the hunt has one (`failing` reproductions). Done means the script prints `PROVEN`.
- A quality gate in the build: `oxfmt` for format, `oxlint` with a strict preset, `tsrs` for types, and a shape scan for deep nesting, walls of code and copied blocks.
- A security scan in the build and in the hunt. A leaked key is reported for the owner to rotate. The skill never rotates one.
- Two screen scans in the build and in the hunt. Both must read 100. A false alarm is silenced with `ustack-ignore: REASON`, and every ignore is counted. The scans read source only: contrast, widths, touch targets and keyboard use stay in the real browser check.
- A new project with a screen gets a default stack (Solid 2, UI SDK, Effect). Versions are looked up at run time, and you can say no. An existing repo keeps its own stack.
- An optional fast path: one measured hot function moved to Rust, replayed against recorded calls. The skill asks first, every time.
- A depth pass in every skill: what would a top professional do here that nobody asked for?
- Lean on tokens: each skill file is under 100 lines, and detail loads only when its step starts.

## Layout

```
skills/<name>/SKILL.md        the phases
skills/<name>/references/     detail, loaded on demand
skills/<name>/scripts/        the eight scripts
shared/                       the one master copy of shared files
scripts/sync.py               copies shared/ into each skill
shared/partial/               files shared by some skills, not all
scripts/check.py              the repo's own check
scripts/e2e.py                runs the documented command flows in a scratch repo
```

Edit shared files in `shared/` only, then run `python3 scripts/sync.py`.

## License

MIT
