# Hunting implicit state machines

An implicit state machine is state that many places change, with the rules spread across those places and written down nowhere. It is the richest source of deep bugs.

## Find them

Signs in the code and the data:

- a field named status, state, stage, phase or step;
- several yes/no fields on one record that are not free to combine (sent and failed, active and deleted);
- timestamp fields used as state ("has a paid time" means paid);
- a job, lock or lease field with an owner and an expiry;
- the same list of values in several switch or if chains;
- a counter of attempts next to a retry.

## Rebuild the table from the code

For each machine, read the code as it is. Do not trust documents.

1. **States.** Every value the code can write, plus every value found in real data. A value in data that no code writes is a suspect.
2. **Moves.** For every write site: from which states, on which event, under which conditions, to which state. Note file and line.
3. **Guards.** The conditions each write site checks. Mark where sites disagree.
4. **Stored values.** For each state, what the record looks like in storage: every field that must be set or empty.
5. **"Never" sentences.** What must never happen, taken from the product rules ("a cancelled order is never charged").
6. **Owner.** Is there one function every write passes through? If not, write "none".

Write it in the table format of the state machine reference, then run `machine.py check FILE.md`. Each problem it prints is a suspect to look at.

## What to look for

| sign | why it is a suspect |
|---|---|
| a write with no "from" condition | it can overwrite any state, even a final one |
| a state with no way out | work gets stuck there for ever |
| a final state that some code leaves | closed things reopen |
| two sites, same move, different guards | the weaker one is a way round the rule |
| a move with no handling of "someone else moved it first" | a lost race passes unseen |
| a combination of fields with no row | nobody decided what it means |
| a value in data that the table lacks | old code, a manual edit, or a missed path |
| a state written before its side effect, or after | a crash between them leaves a lie |
| one business action spread over several separate writes | half-done records |
| a check that only logs and never refuses | the rule was never enforced |

## Confirm with data, read-only

For each "never" sentence and each row with no table entry, count real records. Then, for each suspect move, find a real example, or build one in a test.

## Prove with tools

- **Property test**: random event sequences through the real code, compared with the table. Any state the table does not allow is a finding.
- **Model check**: `machine.py tla FILE.md NAME OUTDIR` writes a starter model. Add the second actor, the retry and the crash. Run `npx everystate`. A trace that breaks a "never" sentence is a suspect. Reproduce it in real code before you call it a bug.
- **Control**: the model must fail when you remove a guard. If it cannot fail, it is too weak to trust.

## What the fix looks like

The fix for an implicit machine is to make it explicit: one table, one owner function that every write goes through, a write that filters on the state it expects, and callers that handle all four results (written, already done, lost race, illegal). Turn it on in two steps: shadow (log what would be refused), then enforce (refuse). Tests always run in enforce. Keep a short list of raw writes still allowed. It may only shrink.
