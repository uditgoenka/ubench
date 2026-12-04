# Adversarial hunt

- Concurrency: [REDACTED] added. The hook reads Tasks.md once.
- Boundary: zero task rows gives 0/0 0% with no division. One of two gives exactly 10 of 20 marks (tested).
- State corruption: a failed relock exits before the card is saved. No finding.
- Error path: CONFIRMED BUG, fixed. An undecodable Tasks.md made the stop hook skip its block. Failing scenario: Tasks.md with bytes 0xff 0xfe beside an active ledger; stdout was empty. Now the block prints. Locked test added.
- Contract: tracker status prints the same lines, plus the note in brackets when a row has one. The stop hook reason gains one line.

Mutation smoke: with tracker.progress removed, two tests fail; with the suppress removed, one test fails (seen in the red runs).

Confirmed bugs open: [REDACTED].
