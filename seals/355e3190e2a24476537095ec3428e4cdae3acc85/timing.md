# Gate timing

Head: 355e3190e2a24476537095ec3428e4cdae3acc85
Script time: 18.5s
Phase time: 35s
Idle time: 73.7s
Budget: WITHIN_BUDGET

## Phases

| Phase | Name | Verdict | Seconds |
|---|---|---|---|
| 0 | preflight | PASS | 0 |
| 2 | static | PASS | 0 |
| 3 | tests | PASS | 0 |
| 1 | spec | PASS | 0 |
| 4 | regression | SKIP | 23 |
| 5 | review | PASS | 0 |
| 6 | zero-tech-debt | PASS | 0 |
| 7 | react-health | SKIP | 0 |
| 8 | security | PASS | 0 |
| 9 | adversarial | PASS | 0 |
| 10 | review-verification | PASS | 0 |
| 11 | final-verification | PASS | 12 |

## Commands

| Command | Seconds | Exit | Timed out |
|---|---|---|---|
| command | 7.9 | 0 | no |
| python3 tests/run.py | 10.6 | 0 | no |

## Idle gaps

- 73.7s between phase 3 and phase 1

## Attempts

1 (current: 1796389192000-97744)
