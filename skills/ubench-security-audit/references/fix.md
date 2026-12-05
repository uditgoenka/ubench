# Fix and verify

A finding the user approved to fix follows this loop. The loop is the same for every
severity: red check, smallest fix, climb proof, tracker update.

## The six cause questions

Before any edit, answer these in one sentence each, in the run notes:

1. What exact input or state triggers the weakness?
2. Where does that input enter, and where does it act?
3. Why did the guard that should have stopped it not exist or not fire?
4. What is the smallest place to put the fix so every caller passes through it?
5. What else uses the same path and needs the same fix?
6. What rule or check makes this class of bug unable to return?

## Red first

Write the re-test from `05-re-test.md` as a command that fails today: the probe itself, or a
test that exercises the hole. Run it, keep the failing output. The climb locks on it:

```sh
python3 $S/climb.py init fix-SLUG --goal "close finding F001" \
  --check "python3 test_finding_f001.py" \
  --score "failing: (\d+)" --direction min --target 0 \
  --lock test_finding_f001.py
```

Never edit the locked check to pass. A re-test that turns out wrong gets `climb.py relock`
with the reason.

## The fix

The smallest change at the place every caller passes through (the shared guard, not one
call site). One fix is one commit, message names the finding id. No fix touches anything
outside the finding's asset, and no fix rotates a secret: rotation stays with the owner.

## Proof

- `climb.py try fix-SLUG "what changed"` after each edit; a win stays, a loss undoes.
- Done only when `climb.py status fix-SLUG` prints `PROVEN`; quote that line.
- Then `python3 $S/audit.py set TRACKER 'TEST NAME' status=pass evidence="climb fix-SLUG PROVEN"`.
- Then `python3 $S/gates.py audit FOLDER` still reads 0, and `scan.py security ROOT` still
  reads `security problems: 0` (or the same count as the recorded baseline).

## When a fix is out of reach

A finding the user approves but the agent cannot fix cleanly goes back to the report as
`status=reproduced` with the reason in `fix`. It is never marked `pass` and never silenced.
The owner decides: delegate to `ubench-plan`/`ubench-build`, accept the risk in writing, or
leave the tracker row as it is.
