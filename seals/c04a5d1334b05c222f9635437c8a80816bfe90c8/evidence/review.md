# Phase 5 code review

External reviewer (open-code-review, zai/glm-5.4) ran over main..c04a5d1 earlier this
session: 7 of 19 file groups completed before LLM timeouts, 8 comments total.
Session caf9eb7a-0db0-4685-bac3-9ca5190fc5d9.

Findings and their state at HEAD:

| Id | Severity | Finding | State |
|---|---|---|---|
| A | critical | gates.py audit() reads lowercase status/test keys; audit.py writes Test/Status headers; DictReader is case-sensitive so the done-check can never reach 0 | FIXED in c04a5d1: keys normalised lower-case, self-test now uses the real header and covers the empty-status branch |
| B | medium | self-test never exercised the tracker has-no-status branch (fixture header lowercase masked A) | FIXED in c04a5d1: Test,Status fixture, empty status asserts >0, filled asserts ==0 |
| C | low | '[REDACTED]' hint in the no-findings message was not implemented | FIXED: text.strip().lower()=="[REDACTED]" special case |
| D | low | short hand-edited findings row crashed None.strip() | FIXED: (r.get(...) or "") pattern, with-open newline="" |

Remaining 12 reviewer groups timed out on the LLM (model-side, not code-side). Their files
are all byte-copies of shared scripts (synced) plus the new skill's scripts, which pass
self-tests, property tests (28/0) and e2e (0 problems).

Pass-1 CRITICAL: [REDACTED] outstanding. Pass-2 INFO: [REDACTED] new.
