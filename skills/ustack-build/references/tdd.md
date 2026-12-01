# Test first, in vertical slices

## The loop: red, green, refactor

1. **Red.** Write one test for one behaviour. Run it. It must fail for the right reason: the assertion, not an import error or a typo.
2. **Green.** Write the least code that passes. Nothing the test does not ask for.
3. **Refactor.** Only on green. Run the tests after each small change.

One test at a time. Never write all the tests first and all the code after: tests written in bulk check the shape you imagined, not the behaviour you learned on the way.

## Vertical slice

A slice delivers one behaviour through every layer it needs: entry point, rules, storage, and the screen when there is one. It ends in something a user or a test can see. Do not build one whole layer and then the next. The first slice is the thinnest end-to-end path. Each later slice adds one behaviour.

## Test through the public interface

- A test calls what real callers call and checks what they can see. It does not reach into private helpers or assert on internal calls.
- A good test survives a rewrite of the insides.
- If the behaviour has no public seam, make one: a function, a route, a command. A test that needs to reach inside is a sign the seam is in the wrong place.
- Prefer deep modules: a small interface over a lot of behaviour. They need few tests and few fakes.

## Fakes

- Fake only the edges you do not own: network, clock, randomness, payment.
- Prefer the real database and the real queue in tests when they run fast enough.
- A fake must be checked against the real dependency once, with a contract test. A fake nobody checks drifts until it lies.
- Build a fake from the real module and override only what the test needs. A hand-written fake misses what the real one gains later.
- Never fake the thing under test.

## Assertions

- Assert exact values. No loose matchers that accept anything of a type, and no assert that accepts either of two shapes.
- A test with no assertion, or a runner that ran zero cases, is a failure. Use `--ran` on the score keeper to count cases.
- No catch-all around a planned failure: make the dependency throw a named marker and expect that marker.
- See each test red once. To trust an old test, break the code on purpose and watch it fail.

## Fixing a bug inside a build

1. Reproduce it as a failing test at the level where a user would meet it.
2. Check that the test fails on the commit before your fix.
3. Find every caller of the function you will change.
4. Fix the cause where all callers pass through, not the one path the report named.
5. Keep the test.

## State

Add the table row. Run `machine.py check`. Write a red test for the nearest illegal move, then for the new move. Change the owner function only. Callers handle the four results: written, already done, lost race, illegal. Run the suite in enforce.

## The score keeper

```
python3 <scripts>/climb.py init NAME --goal "orders can be sent" \
  --check "npm test -- orders" --score "(\d+) failed" --ran "(\d+) tests" \
  --target 0 --lock tests/orders.test.ts
python3 <scripts>/climb.py try NAME "send moves draft to sent"
python3 <scripts>/climb.py status NAME
```

- `init` needs a clean tree and refuses a check that is already green, has no score line, or ran zero cases.
- `try` runs the check. A better score is committed. A worse or equal score is undone, so commit nothing by hand between tries.
- `--fix` keeps an equal score: use it for refactors and cleanup.
- `--guard CMD` adds a command that must stay green (lint, types, the boundary check).
- Locked files cannot be edited. `relock NAME --why "..."` is for a check that was wrong, and the reason goes in the report.
- Three losses in a row print `STUCK`. Stop and think before the fourth.
- A loss undoes every uncommitted change outside the run folders (`ustack-plan/`, `ustack-bug-hunter/`), so trackers and ledgers survive, and half-done code does not.
- One climb at a time in one tree. Independent slices may run side by side, each in its own git worktree with its own climb, and only when their files do not overlap.

## Four passes per slice

1. **Implement** until the check is green.
2. **Re-read as an expert** in this field: what would they change?
3. **Hunt defects**: empty, one, many, twice, late, wrong role, crash in the middle.
4. **Polish**: names, messages, dead code.

A defect found in pass 2 or 3 gets a red test first.
