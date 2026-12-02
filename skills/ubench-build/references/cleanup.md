# Clean: untangle, then comments

Run after the proof phase and before review. Behaviour must not change: the score stays at target and every try uses `--fix`. Scope is the files this run touched and their direct callers. Trouble seen elsewhere goes into `Tasks.md` as a note, not into this diff.

## Untangle

Look for five things.

1. **Hidden links.** Two places that must change together, with nothing that says so: a rule written twice, two switches over the same list, a magic string shared by sender and receiver, code that works only when called in one order. Fix: give the rule one home, or add a test that fails when the two drift.
2. **Needless links.** A module that knows more than it needs: reaching through one object to get another, importing a layer for one value, shared state that several places change. Fix: pass the value in, narrow the interface, move the state behind its owner.
3. **Surplus.** Code with no caller, flags that never flip, options with one value, wrappers that add nothing, an abstraction with one user. Fix: delete it.

4. **Tests that guard nothing.** A test that cannot fail, repeats the code line for line, or is tied to internals. Break the code on purpose: if the test stays green, delete the test. A test that pins real output stays.
5. **Suppressions.** Every lint or type suppression in the touched files. Fix the cause and delete it, or keep it with one line of reason.

Then list every **special case**: each branch that names one customer, one type, one date or one id. For each, choose one: fold it into the general rule, move it to data or configuration, or keep it with a test and a one-line reason. A special case nobody can explain gets a test of today's behaviour before anyone touches it.

Rules:

- One change per try.
- No new abstraction unless it removes at least two special cases or two copies.
- Deleting beats moving. Moving beats wrapping.
- Shorter is not the goal. Fewer things to hold in your head is.

## Comments

For each comment in the touched files, ask what job it does.

| the comment | do this |
|---|---|
| repeats what the code says | delete it |
| explains a workaround | fix the root cause, then delete it. If the cause is out of reach, keep one line with the condition for removal |
| states a constraint ("call after X", "never empty here") | encode it as a type, an assertion, a test or a lint rule, then delete it |
| tells history, names a person, a ticket or a plan step | delete it. Version control has it |
| is commented-out code | delete it |
| says why a surprising choice was made, and the code cannot say it | keep it, one line |

Leave licence headers and public API documentation alone. Do not touch comments in files this run did not change.

A comment is often a bug report in disguise: "temporary", "hack", "should never happen", "do not remove". Read each one as a lead. Check whether the thing it fears can happen, and write the test.
