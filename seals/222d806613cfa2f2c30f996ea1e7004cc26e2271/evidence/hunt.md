# Phase 9 adversarial bug hunt

Five personas probed the new scripts with concrete commands run this session (probe script
executed in a scratch dir; all probes passed):

| Persona | Probe | Result |
|---|---|---|
| concurrency | two `audit.py new demo` runs back to back | PASS: 01-demo and 02-demo, no clobber (max+1 over existing names) |
| boundary | slug `../../etc` and empty slug | PASS: slug sanitized to `01-etc`, no path escape |
| state-corruption | `audit.py set` with mixed-case test name; unknown name | PASS: case-insensitive match works; unknown row exits nonzero |
| error-path | `consent.py check` on an unwritable run folder | PASS: stays silent, exit 0, no nag loop |
| contract | `gates.py audit` against a fresh `audit.py new` folder | PASS: nonzero with `audit problems:` (deliverables missing, as designed) |

Mutation smoke: flipping the case-normalisation line in gates.py audit() (dropping the
lower() map) was the exact bug the external reviewer found earlier; the strengthened
self-test now fails on it (empty Test,Status row asserts >0). Coverage gap closed.

No confirmed correctness bug remains. Non-blocking observations: audit.py `finding()` uses
a whitespace-split CLI (k=v pairs), so a value containing a space must be quoted by the
caller; documented in the usage string.
