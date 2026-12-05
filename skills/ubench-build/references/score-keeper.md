# Score keeper

`climb.py` turns "done" into a number that a command prints. A step that improves the number is committed. A step that does not is undone. You never write the number.

## The loop

1. `python3 $S/climb.py list`. An open climb for this work is resumed, not started again.
2. Write a check that fails today and prints a number. Commit it.
3. `python3 $S/climb.py init NAME --goal "..." --check "CMD" --score "REGEX" --ran "REGEX" --target 0 --lock FILE`. It refuses a check that already passes. It moves to its own branch `climb/NAME`, so the branch you started on stays as it was.
4. Change one thing. `python3 $S/climb.py try NAME "idea"` prints `KEPT` (committed) or `UNDONE` (every uncommitted change outside the run folders is thrown away).
5. `python3 $S/climb.py status NAME` ends in `PROVEN` or `NOT PROVEN`. Quote its output as the proof. Nothing is called done before `PROVEN`.

## Commands

| Command | Use |
|---|---|
| `init` | `--check` (repeat it and the scores add up), `--score`, `--ran` (count of cases that ran; zero is a failure), `--target`, `--direction min\|max`, `--lock` (repeat; file or folder), `--guard "CMD"` (must exit 0 on every try, for example the full tests), `--runs N` (median, for a noisy number), `--holdout "CMD"`, `--max-steps N` |
| `try NAME "idea" [--fix]` | One step. `--fix` also keeps an equal score: for cleanup, where behaviour must not move. Without it, work that leaves the score equal is undone, also when the score is already at the bar: commit such work yourself or use `--fix`. |
| `relock NAME --why "..." [--lock FILE] [--check CMD] [--score REGEX] [--ran REGEX]` | The only way to change a locked check or add one. It commits the check and measures again. `--check`, `--score` and `--ran` replace a wrong check command or regex: never edit the card by hand. The score may go up: that is a found bug, not a loss. |
| `holdout NAME` | `python3 $S/climb.py holdout NAME` runs the held-out check again. A climb with a holdout is not proven until it passes. |
| `raise NAME TARGET --why "..."` | Sets a harder bar. Never an easier one. |
| `budget NAME --steps N` | Adds steps after `Budget used`. Ask the user first. |
| `review NAME "text"` | Logs a review finding or what blocks. It shows in `status`. |
| `drop NAME` | Ends a climb and goes back to the starting branch. The climb branch stays. |
| `list` | Every climb in this repo with its best score and `PROVEN` or `open`. |

## A check worth locking

- It fails today, for the reason you mean. Run it and read the output first.
- It fails again when you break the code on purpose. A check that cannot fail proves nothing.
- It counts cases and uses `--ran`, so a run of zero cases is not a pass.
- It tests behaviour through the public interface, not words in a file.
- A holdout is a second check the steps never read. It catches a fix shaped to the first check only.

## Findings raise the score

One failing test per finding: a review note, a mutation survivor, a counterexample, a scan hit, a new bug. Add it with `relock NAME --why "found <thing>" --lock TEST`. The score goes up, then `try` brings it down. A finding with no red test is an opinion. With a count-up score (`--direction max`), `raise` the target after a relock that adds cases: a bar left at the old total is still met when cases drop.

## Never

- Never edit a locked file to pass. Never write, round or guess a score.
- Never weaken a check, skip a case or mock the thing under test to get a win.
- Never start a second climb in the same working tree while one has uncommitted work: a loss undoes it. Work in parallel only in separate git worktrees, one climb each.
- Never let a helper agent run `climb.py`, `tracker.py` or `gates.py`, or edit `GATES.md` or `Tasks.md`. It commits its slice; the main session merges it and runs the score keeper.
- Never report `PROVEN` from memory. Run `status` in this run and quote it.

## Stuck

`STUCK` prints after three losses in a row. Stop guessing. Run the 25 options pass in deep-thinking.md, pick the survivor, and log what blocks with `review`. `Budget used` means stop and ask the user.
