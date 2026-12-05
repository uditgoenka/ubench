# State machines: make every one explicit

An implicit state machine is a thing whose stored value changes in steps (a status, a stage, a flag pair, a set of dates) while no single place says which steps are legal. The rules hide in many writes. That is where the deep bugs live.

## 1. Find the stateful things

Look for: status and stage fields, boolean pairs that cannot both be true, date fields that mean "done", counters with limits, locks, job claims, retry counts, anything a queue or a timer touches. A thing with a lifecycle is a machine even when nobody named it.

Do two passes. The first pass finds fields named status, state or stage. The second pass finds what that search cannot see: a state kept in dates or in a flag pair, a state nested in a list or in an untyped object, and a model the first list left out. Search the write filters for it: a field that a write filter reads is a state, whatever its name.

## 2. List what is really stored

Read real data, read-only, and count the distinct values of each state field. Old values, misspelt values and empty values are states too. A table that leaves out a stored value is wrong on day one. If there is no data yet, write `stored: none yet`.

## 3. Write the table

```
## Machine: Order
start: draft
end: paid, cancelled
stored: draft, sent, paid, cancelled
| from | event | guard | to |
|---|---|---|---|
| draft | send | has items | sent |
| sent | pay | amount matches | paid |
| sent | cancel | | cancelled |
```

Run `python3 scripts/machine.py check FILE.md`. It prints `machine problems: N` and names each hole: a state nobody can reach, a state with no way out, an end state with a way out, a state that can never finish, two rows for one trigger, a stored value with no row. Below the table write the "never" sentences in plain words ("a paid order is never charged again"). They become invariants and tests.

A row you did not read in the code is a guess. Start its guard with `inferred:` and say what to confirm. The check prints `inferred rows: N of M`; zero problems with inferred rows is a well-formed table, not a confirmed one. A machine with no status field (its state is read from dates or flags) is written the same way: name the fields that give the state, and write `stored: none yet`.

## 4. One owner function per machine

All writes to the state field go through one function. It:

- takes the current state it expects and the event;
- picks the move from the table, never from an if-chain spread across callers;
- writes with compare-and-set: the write filter includes the expected state and every guard;
- returns one of four results and the caller handles each: **written**, **already done** (same request ran before; safe), **lost race** (someone else moved it first; re-read and decide), **illegal** (the table has no such move; this is a bug or a bad request).

"Refused" and "not found" are different answers. Never fold them into one. "Already done" writes nothing, and side effects (counters, events, messages) run only on "written".

## 5. Moving old writes behind the owner

- Keep every condition the old write had in its filter. A dropped condition is the most common new bug.
- One business action is one atomic unit. If it changes two records, both change or neither does. Check what a crash between the two writes leaves behind.
- Read the state inside the unit, not before it.
- Before a writer moves, pin its output today with a test. The move must not change it.

## 6. Where raw writes hide

A raw write changes the state field without the owner. Search beyond the main code path: one-off scripts, cleanup and archive jobs, retry and recovery paths, counters, upserts, job claims, bulk updates, admin tools, tests that set up data, migrations.

A search for the literal `status: "value"` is a floor, not a count. It misses a nested or dotted key, a value held in a variable, a model called by another name, a write through the raw collection, and a write of the dates or flags that carry a derived state. Count each of these forms too, and plant one case of each in the counter's self-test, so a zero is not a blind probe.

Keep them out with two guards:

- a ratchet test: it lists the raw writes allowed today and fails when the list grows. The list only shrinks, down to zero;
- a bypass log: each raw write that slips through is logged with its caller.

## 7. Modes: off, shadow, enforce

- **off**: the owner is not consulted.
- **shadow**: the owner checks and logs what it would refuse, and the old write still runs, on the record the old code picks. Read the shadow log; each line is a bug or a missing table row. Before enforce, read it for refusals and non-fatal lines, not only crashes.
- **enforce**: an illegal move throws.

Ship in enforce. Run every test in enforce. A suite that passes only in shadow has proven nothing.

## 8. New feature recipe

1. Add the row to the table. Run the check.
2. Write a red test for the nearest illegal move.
3. Write the red test for the new move.
4. Change the owner function. Callers do not learn new rules.

## 9. Proof

- `machine.py check` reads 0.
- A property test drives random event sequences through the owner and compares each result with the table.
- For a machine two actors can touch, a model check (`machine.py tla` writes the starter).
- The ratchet list is empty and the tests run in enforce.
