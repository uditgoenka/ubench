# Plan files

## Folder

```
ubench-plan/NN-slug/
  01-brief.md            outcome, constraints, non-goals, acceptance criteria, options
  02-decisions.md        design tree, answers, open items
  03-glossary.md         the words
  04-architecture.md     forces, style, Layers table, proof for the chosen style
  05-state-machines.md   one table per stateful thing
  06-user-stories.md     numbered stories
  07-adr/                decision records
  08-solution.md         the spec
  09-test-plan.md        what proves it
  Tasks.md               the tracker
  GATES.md               the done ledger
```

Write them in this order. To skip a file, write one line in it that says why ("no stateful thing in this change").

## User stories (`06-user-stories.md`)

```
S3. As a <role>, I want <action>, so that <benefit>.
    Accept: <a check someone else can run>; <another>
    Machine: Order (send, cancel)      Gate: G4
```

- Number them. Cover every role.
- Cover the unhappy paths: refused, empty, late, twice, half done.
- Each story has at least one Accept line with a measure. "Works correctly" is not one.
- A story that changes state names its machine and events.

## Solution (`08-solution.md`)

Sections, in order:

- **Problem**: from the user's side.
- **Solution**: from the user's side.
- **Implementation decisions**: modules and their public interfaces, data shape changes, contracts between layers, the move plan for old data. No file paths or code that will go stale.
- **Testing decisions**: what a good test is here (behaviour through public interfaces), which module gets which kind of test, where real dependencies are used and where fakes are. A fake must be checked against the real thing once.
- **Out of scope**.

Prototype rule: when a throwaway prototype answered a question, record the answer only. List its shortcuts (no login, no errors, fixed data) under "not carried over".

## Test plan (`09-test-plan.md`)

| what | kind | command | proves |
|---|---|---|---|

Kinds: example test, property test, model check, mutation, browser story, boundary check, state table check. Each row is one command that prints a number and can fail.

It must hold:

- per machine: a property test over random event sequences, compared with the table;
- per flow with two actors, a retry or a crash: a model check;
- mutation on the owner functions;
- the proof row for the chosen architecture style;
- for screens: a real browser story per user story, with empty, loading and error states;
- for a change: a test that shows old data still works.

## Gates (`GATES.md`)

```
- [ ] G1: Order table has no holes
  RUN: python3 <scripts>/machine.py check ubench-plan/01-orders/05-state-machines.md
  WANT: machine problems: 0
- [ ] G2: A user sees the empty state on a new account
  MANUAL: open /orders on a new account in a real browser; the empty state shows
```

- At least one gate per acceptance criterion.
- RUN must be able to fail. WANT must not match empty output.
- RUN lines hold the real path of the scripts folder, not a placeholder. Commands run from the repo root.
- A gate that proves something is absent needs a control: put CONTROL in the title and show the check goes red when the thing is present.
- Never write a PROOF line by hand. The script writes it.
- To drop a gate: `DROP: G3 <reason>`. A dropped gate shows up in the final report.

## Tasks (`Tasks.md`)

Add rows with `tracker.py add Tasks.md PHASE "TASK"`. Planning rows use the phase names. Build rows use phase `build`, one per vertical slice, in order: "S3+S4: send an order end to end (G4)".

A slice cuts through every layer and ends in something a user or a test can see. The first slice is the thinnest end-to-end path. The riskiest unknown comes next.
