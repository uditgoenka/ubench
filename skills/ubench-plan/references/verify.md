# Plan verification

Run each line. Put the command and its output in the task's proof. A line you could not run is "not verified", never "pass".

| check | how | pass |
|---|---|---|
| State tables | `machine.py check 05-state-machines.md` | `machine problems: 0` |
| Architecture table | `arch.py check 04-architecture.md --plan`, or with the repo root | `boundary problems: 0` |
| Gate ledger | `gates.py lint GATES.md` | no findings |
| Stories to tasks | `gates.py plan FOLDER`: every story id appears in a build row and names a gate | none missing |
| Criteria to gates | every acceptance criterion names a gate | none missing |
| Decisions | `gates.py plan FOLDER` counts an `open` item without an owner; no `unverified` fact the user has not accepted | none |
| Glossary | every term in the stories is in the glossary; no "avoid" word is used | none |
| Machines and stories | `gates.py plan FOLDER` counts a machine that no story names; every event in a table appears in a story or is marked as a system event; every state-changing story names its machine | none missing |
| Style proof | the test plan has the proof row for the chosen style | present |
| Non-goals | no story or task serves a non-goal | none |
| Slice size | each build row is one sitting of work | split if not |

## Fresh-eyes read

Read the folder top to bottom as the builder who never saw the chat. Mark every place you had to guess: a missing name, a vague word, an order that is not stated, a "should" with no measure. Fix each one in the file, not in your head.

## Report

```
Plan: ubench-plan/NN-slug
Outcome: <one line>
Style: <style or mix>          boundary problems: 0
Machines: <names>              machine problems: 0
Stories: N   Slices: N   Gates: N (M manual)
Open: <items with owners, or none>
Not verified: <items, or none>
```

Only numbers a command printed in this run go in the report.
