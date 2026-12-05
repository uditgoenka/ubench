# Formal checks: property tests, model checks, mutation

## Five rules

1. **True to the code.** A model or property copies the real guard and the real write filter from the code, not from the plan. A model of the code you wish you had finds nothing.
2. **Able to fail.** See every check red once: seed the bug, or run it on the commit before the fix. A check never seen red proves nothing.
3. **A finding stays a finding.** A counterexample is a suspect until a real test reproduces it against real code.
4. **Honest bounds.** Say the sizes (2 actors, 3 records), the number of runs, and what is left out.
5. **One command.** Each check is one command that prints a number and exits non-zero on failure. It goes in the gate ledger.

## Property tests

Use when the code has a shape. If the shape is buried in I/O, pull the pure part out first.

| property | form | fits |
|---|---|---|
| Roundtrip | decode(encode(x)) = x | parse and print, save and load |
| Inverse | undo(do(x)) = x | apply and revert |
| Oracle | fast(x) = simple(x) | rewrites, optimised paths |
| Idempotence | f(f(x)) = f(x) | retries, normalising, event consumers |
| Invariant | holds before and after | totals, limits, state tables |
| Easy to verify | check(solve(x)) | scheduling, sorting, allocation |
| Commutativity | f(a,b) = f(b,a) | merges, order of events |
| Associativity | f(f(a,b),c) = f(a,f(b,c)) | batching, chunking |
| Identity | f(x, empty) = x | defaults, no-op inputs |

Strength, weak to strong: no crash, type kept, invariant, idempotence, roundtrip or oracle. Assert the strongest one the code supports.

Two ways a property proves nothing:

- **Tautology**: the test repeats the code's own formula. Constrain the result without recomputing it.
- **Vacuity**: a filter throws away nearly every input. Build valid inputs in the generator and check how many cases ran.

For a state machine, generate sequences of events, run them through the owner function, and compare each result with the table.

Feed the edges on purpose: empty, one, many, duplicates, the same key twice at once, limits and limits plus one, and for time: midnight, month end, clock change days and several time zones (sweep the whole range, do not sample three points).

Keep each shrunk counterexample as a fixed test. Libraries: fast-check (JS, TS), Hypothesis (Python), proptest (Rust), jqwik (Java), rapid (Go). A missing library is installed, not asked about: see Missing tools.

## Model checks (TLA+)

Use when two actors can touch one record, when work is retried, or when a crash can land between two writes. One folder per risky flow:

```
models/<flow>/
  <Flow>.tla       the flow: one action per real write, with its real filter
  today.cfg        the code as it is; fails while a bug exists
  bug-<name>.cfg   one per known bug; each must fail with that bug's trace
  fixed.cfg        every guard on; must pass
  check.sh         runs them all, prints "missed: N"
```

A config holds `SPECIFICATION Spec`, the `INVARIANT` lines and `CHECK_DEADLOCK FALSE` when the flow may rest. Run with `npx everystate <Flow>.tla` (see its help for the config and JSON flags; a violation exits non-zero). `missed` counts configs whose result is not the expected one, so a bug config that passes is a miss.

Writing the model:

- variables are the stored fields; actions are the writes; guards are the write filters, copied exactly;
- add a second actor, a retry and a crash action. Most bugs need one of the three;
- invariants are the "never" sentences from the state table.

Each counterexample becomes a real test with the same order of steps. Force the order with a barrier or a hook, not with sleeps.

## Mutation testing

Mutation tests the tests: change the code a little and see if a test notices.

| stack | tool |
|---|---|
| JS, TS | Stryker |
| Python | mutmut |
| Rust | cargo-mutants |
| Java, Kotlin | PIT |
| Go | a Go mutation tool such as Gremlins |

Run it on changed files only. A missing tool is installed first: see Missing tools. When the install fails, do it by hand in the owner function, one change at a time: flip a boundary (`<` to `<=`), remove a guard, swap two states, drop a filter condition. Expect a red test, then restore. Commit the file before you change it by hand: restoring it also wipes a fix you had not committed. In a shared tree, set work aside by copying files to a hold folder, never by stash position. A mutant that survives is a missing test: write it. Report killed and survived counts as measured.

## When to run which

Property tests on every slice that has rules. A model only for flows with two actors, retries or crashes. Mutation on the changed files before review.

## Missing tools

A tool these files name is missing when it supports the repo's language and is not in the repo's dev dependencies or on the path. Install it. Do not ask first.

- Use the package manager whose lock file is in the repo. Never make a second lockfile.
- Add it as a dev dependency, at the newest version the registry lists (`npm view NAME version`). Say the name and version in the report.
- No package file in the repo: run it one time (`npx --yes NAME@VERSION`, `uvx NAME`) and add nothing.
- The tool does not support the repo's language: skip it and use the repo's own tool.
- The install fails: quote the error. The gate stays open, and the check is "not verified".
- The repo already has another linter, formatter or type checker: ask before you replace or remove it.
