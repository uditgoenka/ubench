# Prove

Run after the slices are green and before cleanup. Each line is a command that prints a number. Add each as a gate, so the done-checker reruns it at the end.

## Order

1. **Narrow tests** for everything this run touched, in enforce.
2. **State tables**: `machine.py check FILE.md` reads `machine problems: 0`. The table matches the code: every state the code writes is a row, and every row has a test.
3. **Boundaries**: `arch.py check FILE.md ROOT` reads `boundary problems: 0`.
4. **Property tests**: one per rule that has a shape. For each machine, random event sequences through the owner function, compared with the table. Report the number of runs.
5. **Model check**: for each flow with two actors, a retry or a crash. `machine.py tla FILE.md NAME models/name` writes a starter. Copy the real guards and write filters into it, add the second actor, the retry and the crash, then run `npx everystate`. The config for the code as built must pass. A config with a guard removed must fail. A model that cannot fail proves nothing.
6. **Mutation**: on changed files, and always on owner functions. Each survivor is a missing test. Report killed and survived counts as measured.
7. **Proof for the chosen style**: the row for your style in the architecture reference (events delivered twice and out of order, the failed middle step, a cold and a double run, a rebuild of the read side).
8. **Raw writes**: search for writes to state fields outside the owner function. The ratchet list is empty or smaller than before.
9. **Screens**: the real browser check from the frontend reference.
10. **Types, lint, build**: no new finding.

## Rules

- A counterexample or a surviving mutant is a suspect until a real test reproduces it. Then it is a red test, then a fix through the score keeper.
- Say the bounds: sizes, runs, what was left out.
- Install a missing test library or mutation tool without a question (formal-checks.md, Missing tools). When the install fails, do the manual mutation pass.
- A check that was skipped is "not verified" in the report, with the reason.
- Nothing here changes a locked check.

## Gate rows

```
- [ ] G7: Order owner survives mutation
  RUN: npx stryker run --mutate src/domain/order.ts
  WANT: survived: 0
- [ ] G8: Send flow model holds with two actors and a crash
  RUN: sh models/send/check.sh
  WANT: missed: 0
```
