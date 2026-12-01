# Evaluate the whole codebase

Scope is the whole codebase, not a diff. Read-only in this phase. Use the fastest true source: commands first, reading second.

## 1. Inventory

- **Code skeleton.** List every area with its public names only (exports, routes, jobs, tables). Read bodies later, where a finding needs it.
- **Import graph.** Who imports whom, per area. Mark every cycle and every import that points away from the rules (rules importing delivery or infrastructure code).
- **Files that change together.** From version history, list pairs of files that change together often but do not import each other. Each pair is a hidden link.
- **Stateful things.** Every record with a status, a step, a flag pair or a timestamp that means a state. For each: where it is stored and every place that writes it.
- **Outside systems.** Each one, who calls it, what happens when it fails.
- **Numbers.** Lines per area, files per area, shape problems, security problems, test count and time, and with a screen the `ui.py react` and `ui.py slop` scores. Write the exact command beside each number.

## 2. From pain to root cause

For each pain (a bug class, a slow change, a part nobody wants to touch):

1. **Read the evidence whole**: the error, the log, the history of fixes in that file.
2. **Reproduce or observe it.** A pain nobody can show is marked `unproven`.
3. **Compare with a part that works.** List every difference, however small.
4. **Trace back.** From the bad result, ask what wrote the value, then what called that, until you reach the first place where a different choice would have prevented it. That place is the cause.
5. **One guess, one check.** Say "X is the cause because Y", name the one check that would kill it, run it. If it fails, make a new guess. Do not stack guesses.
6. **Three fixes that each exposed a new link** mean the structure is the cause, not the code. Record a structure issue.

Then group. When many issues trace to one cause, record one core issue: the one fix behind many problems. Order the list so each fix sits above the problems it removes.

## 3. Marks of structure trouble

- A rule written in two places, or two switches over one list.
- A status written from more than one place, or with a raw write that skips the rules (an implicit state machine).
- Something that imports a thing more volatile than itself.
- A special case that names one customer, type, date or id.
- A module that reaches through one object to get another.
- A recovery path that repeats the main path in other words.
- A change that needs edits in many places.

## 4. Redesign from first principles

Ask of the whole system, not of each file:

1. What does this product do, in ten lines, with no word from the code?
2. Which facts must be right at once? Each such group gets one owner.
3. If we built it today with what we know, which parts would not exist?
4. Which one change removes the most core issues?

Write a decision log in `03-patterns.md`: each decision, the issues it removes, what it costs, what would reverse it.

## 5. Done rules for the target

- Few special cases, each with a reason.
- A change lands in one place.
- Nothing imports something more volatile than itself.
- Every stateful thing has one table and one owner function.
- The boundary check reads 0.
