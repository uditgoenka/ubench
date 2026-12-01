# Fix: cause first, proof after

## Before any edit: six answers

Write one concrete sentence for each. "Probably" and "I think" mean you are not ready: scout or test more.

1. **Exact symptom**: the error text, failing assertion or wrong behaviour, copied as it is.
2. **Reproduction**: the smallest commands, inputs and setup that trigger it.
3. **Expected and actual**: what should happen, what does.
4. **Cause, not symptom**: the line, missing check, race or broken contract, with file and line.
5. **Why now**: the change or condition that exposed it (a commit, a data shape, a setting, a dependency).
6. **Blast radius**: every path that depends on the broken behaviour or shares the cause.

Record the failing command and its output before you edit. It is the "before" half of the proof.

When two guesses have been refuted, stop guessing. Write one test that can tell the remaining guesses apart, and run it.

## Pick the route after the cause is known

| route | signs | steps |
|---|---|---|
| Quick | one file, clear cause, obvious place | reproduce, fix, rerun, smallest related check |
| Standard | two to five files, or the fix crosses modules | scout, diagnose, fix, verify and prevent, review, record |
| Deep | system-wide, a design choice, competing fixes, speed or security | scout, diagnose, research, compare options, plan, fix in steps, verify and prevent, review, record |

Several independent bugs in separate areas: one climb each, one after the other. They may run side by side only in separate git worktrees, and only when their files do not overlap. Finish with one check of everything together.

When several fixes are possible, write up to five short fix plans (the repair, the files, the order, the risks, the proof steps) and score them on four things: does it fix the cause, how safe is the blast radius, how small is it, how checkable is it. Take the winner as it is. If none is good, stop and say why.

## The fix

- Fix where every caller passes through: one guard in the shared function, not one per caller.
- The smallest change that removes the cause. No clean-up in the same change.
- Change a test only when evidence shows the test is wrong.
- Never silence a checker to pass: no loose "any" type, no skipped test, no swallowed error.

## After the fix: five proofs

A change that stops the symptom can still break a caller it never ran.

1. The exact reproduction from before now passes.
2. Tests for the changed files and for what depends on them pass.
3. No behaviour in the blast radius got worse: run those tests, or walk those flows.
4. No new lint, type or build error.
5. Public contracts (signatures, response shapes, stored shapes, settings) are the same, or the change is on purpose and called out.

Add a regression test that fails without the fix. Then add the prevention: the type, guard, constraint or check that makes this whole class of bug hard to write again.

## When it fails

- A failed proof sends you back to the six answers, not to another edit.
- Three failed fixes in a row: stop. The design is the problem. Use the 25 options pass, and bring the evidence to the user.
- A regression your fix caused is yours to fix, inside the same scope.
- Ask the user only for a missing decision, a contract change, or anything destructive.

## Review

Risk decides the depth. A one-file, low-risk fix: read the diff and the callers yourself. Higher risk: review the whole flow. A finding that blocks (security hole, data loss, breaking change with no move plan, broken border) gets fixed and reviewed again, three rounds at most. After that, show the findings and let the user choose.

## By kind of failure

- **Failing tests**: fix compile errors first. Collect every failure, group by shared cause, fix shared causes first in dependency order, rerun narrow, then wide.
- **Type errors**: run the checker to zero, grouping errors that share a cause. Use the real type, or an unknown value with a guard.
- **Pipeline failures**: read the failed step's log and the steps before it. Settings, dependencies, permissions and time limits are the usual causes. Reproduce the failing step locally before you push.
- **Log errors**: newest first, small result limits. Take the stack, the code, the time and the repeat pattern. Fix only when the log and the code path agree on the cause.
- **Screen bugs**: name the exact difference from the design. Fix with the existing components. Check in a real browser, with the console and network panel open.

## Record

The tracker row for a fixed bug holds: how it was reproduced, the fix commit, how the fix was verified, the climb name, the prevention added, and the property test when there is one. Report the cause, the changed paths, the proof and what is still not verified.
