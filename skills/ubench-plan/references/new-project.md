# New project: the default screen stack

This file applies in one case only: `python3 $S/arch.py fresh .` printed `project: new`, and the product has a screen. An API, a CLI or a library has no screen: skip this file.

On `project: existing` it does not apply. The repo keeps the stack it has: never propose this stack for a feature or a change in an existing repo. If the user says the repo is new while the script reads existing, show the file the script found and let the user decide.

## The default

| Part | Package | Job |
|---|---|---|
| Views | `solid-js` 2 | components that update only what changed |
| Components | `@ui-sdk/solid` | ready-made accessible parts and tokens |
| Logic and effects | `effect`, with `@effect/ui` | typed state, typed errors, async work |

## Check before you offer

Versions move. Run these in this run and read the output. Never write a version or an install line from memory.

```
npm view solid-js dist-tags
npm view @ui-sdk/solid version peerDependencies
npm view effect dist-tags
npm view @effect/ui version
```

- The peer range decides. Install the `solid-js` version that the `@ui-sdk/solid` peer range names, and every other peer it lists.
- A package that `npm view` cannot find cannot be installed from the registry. Say so. Do not paste a preview-build link as an install line: ask the user if a preview build is acceptable, and take the current line from that project's own docs.
- A pre-release version (beta, rc) is a risk. Name it at the confirm gate.
- Read the current docs of each package before any design. Solid 2 removed several version 1 helpers, and `effect` needs `strict` and `exactOptionalPropertyTypes` in tsconfig.

## The honest limit

`solid-js` and `@effect/ui` are two renderers. Each one wants to draw the page, and they do not nest by default. So the plan must say who draws what:

1. **All three (the default when the checks pass).** Solid 2 with `@ui-sdk/solid` draws the screens. `effect` runs the logic behind an adapter. `@effect/ui` draws only isolated parts, each mounted as a custom element. Use this only when `@effect/ui` can be installed and its current docs confirm that mount path.
2. **Fallback when a check fails.** Solid 2 with `@ui-sdk/solid` draws every screen and `effect` runs the logic. `@effect/ui` is left out. Tell the user plainly which check failed.
3. **The user's choice.** Any other split or stack the user names.

## The gate

The stack is a default, not a rule. At the Phase 1 confirm gate show: the stack, the versions found today, each pre-release flag, the limit above and which option you recommend. Then stop.

- The user says yes: record it.
- The user says no, names another stack, or the request already names one: use theirs. Do not ask again.

## Where it lands

- `01-brief.md` Constraints: the chosen stack and the versions found.
- `02-decisions.md`: the decision, and an ADR. A framework is hard to undo.
- `04-architecture.md`: the screen is a delivery layer. Rules never import `solid-js` or a component package.
- ubench-build reads the stack from the plan. It does not decide again.
