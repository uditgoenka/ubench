# Field lessons

Lessons from a long rebuild of a live product around explicit state machines. Details are removed; the patterns are what matter.

## Where the deep bugs were

Rough shares from a few hundred tracked bugs:

- about half: reading the code with the state table in hand, plus the tests that reading asked for;
- about one in six: running real user stories in a real browser;
- about one in ten each: a locked score check, and illegal moves that threw once the owner ran in enforce;
- the rest: logs, a self-audit of the shadow log, type-aware lint, a model check of write filters, lost-race logs, property tests, one read of a backup, one customer report.

Cheap methods found the most. Formal methods found few, but those few were the ones no review would have seen.

## Lessons

1. **The table must match stored data.** Values nobody remembered were sitting in real records. Count real values, read-only, before you trust a table.
2. **Keep every old filter condition.** Moving a raw write behind the owner and dropping one condition was the top source of new bugs. Keep the same null handling too: a loose check stays loose until a test says otherwise.
3. **Four results, not two.** Written, already done, lost race, illegal. Code that treated "lost race" as "error" retried forever; code that treated "illegal" as "not found" hid real bugs.
4. **Raw writes hide off the main path.** Scripts, cleanup jobs, retry and recovery paths, counters, upserts, job claims and bulk updates. A ratchet list that only shrinks found them; nothing else did.
5. **One action, one atomic unit.** Two writes with a gap between them were found by a model with a crash action, then proven with a real test.
6. **Shadow before enforce, but ship enforce.** The shadow log was a free bug list. Tests that ran only in shadow passed while enforce broke.
7. **Tests drift.** Loose matchers and asserts that accept either shape kept passing after the behaviour changed. Ban them in new tests.
8. **A PASS without measured proof is not a pass.** Result files held PASS rows with no command output behind them. Proof is the command, its exit code and its output, from this run.
9. **Zero cases is not green.** A runner that skipped everything printed success. Count the cases that ran.
10. **A check must be seen red.** A lock test still passed with the lock removed. Remove the thing and watch the check fail before you trust it.
11. **Time is a state.** Windows, zones and clock changes need a sweep of the whole range, not three samples.
12. **Probe races on purpose.** Run the same action from parallel copies with an attempt counter. Count the winners.
13. **No small-fix exemption.** One-line fixes got a red check first, like everything else. Several "obvious" fixes were wrong.
14. **Quiet output.** Runners that print only failures keep the agent's context for thinking.
15. **Review the flow, not the diff.** The bug was often in a caller the diff never touched.
16. **Recheck what you accepted earlier.** A later slice broke an earlier one more than once.
17. **Shadow acts on the same record as off.** A shadow path that picked its record with the new guarded filter changed a different record than the old code would have. In shadow the old write chooses, and the owner only judges.
18. **A repeat writes nothing.** A repeat of a finished move that set its fields again wiped the first run's times and ids. Side effects run only on "written": a counter, event or message sent on "already done" or on a refused write counted work that never happened.
19. **Missing is not zero.** An absent header, a field an older build does not send and a value nobody measured were all read as 0. Store unknown as unknown, and decide what it means at each use.
20. **Recovery and the normal path both act.** Startup recovery redid work the scheduler had already done, and a recovery write was refused once enforce was on. Recovery uses the same owner move as the normal path.
21. **A whole-record rebuild drops fields.** Code that rebuilt a record, a snapshot or a query string from scratch lost what other code had added since. Merge into what is there, or list what is kept.
22. **A fake drifts.** Dozens of tests broke at once because fakes lacked what the real module had gained. Build a fake from the real module and override only what the test needs.
23. **A catch-all hides the crash.** A test that caught every error could not tell the planned failure from an accident. Make the dependency throw a named marker and expect that marker.
24. **The proof takes the fixed path.** A seeded record that skipped the changed branch proved nothing. A plain edit proved only that plain edits were not blocked.
25. **Raise the bar when the suite grows.** A count-up target stayed at the old total after cases were added, so a drop still met it.
26. **The scanner is code.** The scan behind a list that only shrinks got its own red test. A sharper scan found old debt and false hits: read each new hit. An entry names one exact write, never a file or folder. A scan that takes minutes gets skipped.
27. **Settings are part of the release.** One test lists every mode setting, and deploy refuses to start when one is missing. Read a flag at call time, not at import. A test states its own mode.
28. **Not every suspect is a bug.** A fair share were rejected. Reject with evidence, then pin the intended behaviour with a test so the finding does not return. Keep a test that passes before the fix when it locks behaviour that was right by luck.
29. **A swapped provider is checked against saved real responses.** Replay them through the new adapter before you trust the field mapping, the retry rules and the cost numbers.
30. **Label a time-compressed run.** A run with its waits shortened is a different proof. The real-time run is still owed.
31. **A test runner that skips is not a pass.** A selective runner can run zero files and exit 0. Give every check a `--ran` regex, and take proof from a run that names how many cases ran.
32. **A helper never marks its own work done.** A build helper ticked a gate by itself. Only the main session writes the ledger, the tracker and the score.

## How a suspect became a proven bug

A locked check or red test most often. Then: a regression test that fails on the commit before the fix; a test in enforce; a browser story; a property test with a range sweep; a read-only count on real data; a parallel-copy probe.

## What kept a bug from coming back

The test kept in the suite; a ratchet list that only shrinks; a wiring test over every owned record type; choosing the move from the current state before the write.

## Security-audit field lessons (0.1.05)

1. **Verify a critical XSS before it leaves the scanner.** A scanner that sets
   `window.__xss_fired=true` itself can report `executed: true` on its own probe. Reproduce
   with the payload through the app's own form, then check the flag from a clean console.
2. **Brute-force hits need a round-trip.** A wordlist with `#!comment` lines made hydra
   report four valid passwords that were comments. Filter comment lines; a hit is a hit only
   when the credential replays successfully.
3. **Wi-Fi and LAN tools have no cloud target.** Kismet and aircrack-ng install fine and sit
   idle against a web app. Name them in the report as not-applicable, never "pending".
4. **A license wall is a missing tool.** Nessus, Acunetix and Burp Pro that end at an
   activation screen run as their free stand-ins (OpenVAS, ZAP). The tracker row says so.
