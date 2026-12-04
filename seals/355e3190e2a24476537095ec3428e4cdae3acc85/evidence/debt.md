# Zero new tech debt

## Intended end state
A wrong check is replaced through relock with a logged reason. A user sees one bar line from one command, and the stop hook shows the same line.

## Real caller search
tracker.progress is called by the tracker command line and by hook.bars. cmd_relock is called only from main(). task_status is called from the command line and the self-test; its exit code is unchanged.

## Compatibility decision
Nothing retained for compatibility. relock with no new flag behaves as before. No config added.

## Shared-rule ownership
The bar is built once, in tracker.progress. The hook calls it and does not format its own.

## Resulting product shape
One new subcommand, three optional relock flags, one extra hook line. Shared files changed in shared/ only and copied by scripts/sync.py.

## Verification
python3 tests/run.py: prop ran: 42, prop failed: 0. scripts/check.py: problems: 0. scripts/e2e.py: e2e problems: 0. The score keeper prints PROVEN.
