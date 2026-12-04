# Regression comparison

The gate's base/head runner has no test command for this repository type. Repository commands run on both sides.

| Command | Base 8ee8423 | Head 355e319 |
|---|---|---|
| python3 tests/run.py | prop ran: 37, prop failed: 0 | prop ran: 42, prop failed: 0 |
| python3 scripts/check.py | problems: 0 | problems: 0 |
| python3 scripts/e2e.py | e2e problems: 0 | e2e problems: 0 |

No green-to-red change. Each of the five new tests was seen failing before its fix (score keeper log: baseline 2, relock to 2, relock to 1, best 0).
