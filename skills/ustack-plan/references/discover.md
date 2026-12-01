# Discover: scout, brief, confirm

## Scout before you ask

Read in this order and stop when the picture is clear: the request; repo instructions and docs; the code the change touches and its callers; the tests; real stored data, read-only, when state is involved.

Keep two short lists for the brief: **verified** (with the file or command that showed it) and **not verified** (with what would settle it).

## Mode

| mode | signs | what changes |
|---|---|---|
| New product | no repo, or an empty one | choose the style freely; state tables say `stored: none yet` |
| New feature | repo exists, behaviour is added | follow the style, words and tables the repo has; add rows, do not redraw |
| Change | existing behaviour moves | reproduce today's behaviour first; plan the move of old data and old writes |

For a new feature: find the machines it touches, copy their tables from the code as it is today (not from memory), then add the new rows and the nearest illegal move.

## Size check

If the request holds several independent systems, say so and split it: one plan folder per part, built in order. Each plan must end in software that works by itself.

## Brief (`01-brief.md`)

```
# Brief: <name>
Mode: new product | new feature | change

## Outcome
What is true after, that is not true now. One or two sentences a user would agree with.

## Constraints
Hard limits: stack, dates, money, law, what must not break.

## Non-goals
What this plan will not do, even if it looks close.

## Acceptance criteria
Each one can be checked by someone who did not write the code: a command, a screen, a number.

## Verified / Not verified

## Options
### A: <name> (recommended)
What it is, in three lines.
Load-bearing assumption: the one belief that sinks this option if it is false.
Fails first: where it breaks earliest under growth or error.
Cost: rough size.
### B: <name>

## Depth pass
The four answers, a few lines each, and the restated task.
```

Rules:

- Outcome, Constraints, Non-goals and Acceptance criteria come before any option. An option that breaks a constraint is not an option.
- At most three options, and only real ones. If one answer is plainly right, give one and say why the others are not worth listing.
- Lead with the recommendation and the reason.
- Lazy criteria ("works well", "is fast", "handles errors") are rejected. Rewrite each with a measure and a way to see it.
- Do not design in the brief. It says what and why. Phase 2 says how.

## Confirm gate

Show the outcome line, the pick, the non-goals and the not-verified list. Ask one thing: confirm, change, or stop. Do not start Phase 2 on silence or on an answer to a different question. Record the answer in the brief.
