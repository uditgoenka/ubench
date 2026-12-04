# Code review

Diff: climb.py relock, tracker.py status and progress, hook.py bars, three reference texts, version strings, five new tests.

1. relock sets check, score and ran before it measures. When the measure fails the script exits before save(), so the card on disk is unchanged. The removed restore of the old lock was dead for the same reason. CONFIRMED_PASS.
2. relock flags are added only to the relock parser, not to raise. CONFIRMED_PASS.
3. progress counts done and dropped as closed, the same rule task_status uses for open: 0. Zero rows prints 0/0 0% and exits 1. CONFIRMED_PASS.
4. status and progress share one argv branch; other commands unchanged. CONFIRMED_PASS.
5. FOUND and FIXED: hook.py read Tasks.md inside stop(). A tracker file that cannot be decoded raised, and the outer handler skipped the whole hook, so the block was lost. bars() now suppresses OSError and ValueError: the bar is lost, the block stays. Test: test_stop_hook_still_blocks_when_the_tracker_cannot_be_read (red before, green after).
6. A lost line break in SKILL.md step 6/7 from a text edit was found in the diff read and restored.

Pass 1 (injection, race, auth, secrets): no finding. relock --check runs a command through the same path as init --check, given by the same local user. Pass 2: [REDACTED] open.
