# Hunt methods

Work one ranked area at a time. For each method: run it, record suspects, move on. Do not fix while hunting.

## Start from raw material

- **The write paths.** Search for every place a state field is written. This list is the most useful thing in the hunt.
- **Stored data**, read-only: counts grouped by state, and by pairs of fields that should move together.
- **Logs and error stores**: the top repeating errors, and errors that appear only at certain hours.
- **Version history**: files changed most often, fixes that were fixed again, commits with "temporary" or "quick" in the message.
- **Comments**: "should never happen", "hack", "do not remove", "for now". Each is a lead.

## Methods

1. **Raw write search.** List writes to state fields that skip the owner function or the checked path. Each one is a suspect: which guard does it skip, and can a user or a job reach it?
2. **Guard comparison.** For one move done from several places, put the conditions next to each other. A place that checks less is a suspect.
3. **Lost race.** For each read-then-write: what if the record changed between the read and the write? Does the write filter on the state it read? Does the caller notice when zero rows changed, or does it carry on as if it won?
4. **Twice.** Double click, retried job, duplicate webhook, a message delivered twice. Is the action safe to run again? Is there a unique key, and what happens when it collides?
5. **Crash in the middle.** For each action with two or more writes: stop after each write in turn. What does the data look like, and does anything ever repair it?
6. **Stuck states.** For each "in progress" state: what moves it out if the worker dies? Is there a timeout, and who runs it?
7. **Handoff.** Where two stores must agree (database and queue, cache and source, our record and a provider's): which is written first, and what if the second write fails? Count real cases where they disagree. After a provider swap, replay saved real responses through the new adapter.
8. **Time.** Midnight, month end, clock change, another zone, a job that runs late, two schedules that land on the same minute.
9. **Limits.** Zero, one, the limit, the limit plus one, very long text, an empty list where one item is assumed.
10. **Roles and tenants.** Every query that reads or writes by id: does it also filter by the owner account? Can one tenant reach another's record?
11. **Flags and modes.** A feature flag read in two places with different defaults. A check that only logs in shadow mode but was never run in enforce. A flag that deploys reset.
12. **Old data.** Records made before a rule existed. Do they pass today's guards, or sit in a state no code handles?
13. **Error paths.** Caught and ignored errors, a retry with no cap, an error that marks the work as done.
14. **Tests that cannot fail.** A run with zero cases, a loose matcher, a fake that returns what the real thing never would, a skipped test near a known bug.
15. **Unknown read as zero.** A missing field, an absent header, a value never measured: is it read as zero, as empty, or as "fine"? What does an older client that leaves the field out cause?
16. **Recovery path.** Startup recovery, a watchdog, a repair job: does it redo what the normal path already did, and does it pass the same guards?
17. **Whole record replaced.** A save, rebuild or sync that writes the whole record, snapshot or query string: which fields from other writers does it drop?
18. **Logs.** Do logs carry a severity level? A text match misses errors when they do not. A parent line and its child lines are one error, not two. A failure that only logs "retrying" for ever, with no alert, is a suspect.
19. **Screens.** A page load that saves. A URL sync that drops other keys. A screen and a server with different pass rules. Content that mounts late and stays hidden. A preview that differs from what is sent.

## Real data

Ask the data what the rules forbid. One query per "never" sentence:

- records in a final state with a pending job;
- two active records where the rules allow one;
- a child whose parent is gone or closed;
- timestamps out of order (finished before started);
- counters that do not match the rows they count.

Zero rows is a result: record the query and the count. A non-zero count is a suspect with real examples. Keep ids out of reports: use counts.

## Recording

```
python3 <scripts>/tracker.py bug bugs.csv area=billing origin=raw-write issue="refund write skips the paid guard"
```

- `origin` says how it was found: raw-write, lost-race, handoff, real-data, model, property, mutation, review. This shows which methods pay off in this repo.
- One row per cause, not per symptom. Two symptoms with one cause share a row.
- Never upgrade a row without a reproduction. Never delete a row: reject it with the reason.

## When the round finds nothing

Change the angle before you stop: another area, another method, the data instead of the code. Stop only after a full round with no new reproducible bug.
