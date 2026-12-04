# Spec compliance

Requirement (owner request after a long build run with helper agents): fix the holes the run found, show a progress bar on a timer and in the stop hook, release 0.1.03.

| Requirement | State | Where |
|---|---|---|
| relock can replace a wrong check command or regex, with a logged reason | Present | shared/scripts/climb.py cmd_relock; test_relock_can_replace_a_wrong_check_command |
| a long task shows where it is | Present | tracker.py task_status; test_tracker_status_shows_the_note_of_a_task_in_progress |
| one progress bar line | Present | tracker.py progress; test_tracker_progress_prints_a_bar |
| the stop hook shows the bar | Present | hook.py bars, stop; test_stop_hook_shows_the_progress_bar |
| the build skill tells the agent to show the bar every 5 to 10 minutes until 100% | Present | skills/ubench-build/SKILL.md Phase 2 |
| rule for what a helper agent may touch | Present | shared/references/score-keeper.md Never list; SKILL.md step 6 |
| two field lessons | Present | shared/references/field-lessons.md 31, 32 |
| version 0.1.03 and readme | Present | VERSION, three plugin manifests, README.md |

Missing: [REDACTED]. Extra: [REDACTED]. A climb that starts at its target and a check that runs zero cases were already refused by init and --ran: no code change, one field lesson.
