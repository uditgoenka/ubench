# Review: the whole flow

Review as a stranger who will be on call for this code. Small diff: review inline. Large or risky diff: one fresh reviewer may help, given the code and the plan, never your conclusions.

## Scope: the flow, not the diff

For each changed function, open every caller and everything it calls. Trace one request from the entry point to stored data and back to what the user sees. The bug is often in a caller the diff never touched.

## Lenses, one at a time

1. **Plan.** Every story's Accept line holds. Every gate is honest: its command can fail and checks the real thing. Nothing was built that the non-goals exclude.
2. **State.** Every write to a state field goes through the owner function. Callers handle all four results. The write filter kept every condition the old write had. One business action is one atomic unit. Tests ran in enforce.
3. **Architecture.** The dependency direction holds. One owner per piece of data. No query reaches into another module's tables. Events are facts, and consumers are safe to run twice.
4. **Failure.** Each outside call: slow, down, answers twice. Each job: retried, run by two workers, killed in the middle. Each time value: midnight, month end, clock change, another zone.
5. **Tests.** Would each test fail if the behaviour broke? No loose matchers, no zero-case runs, no fake that has drifted from the real thing.
6. **Security and data.** Input checked at trust borders. Access checked on every new route. No secret or personal data in logs, errors or test fixtures.
7. **Simplicity.** Anything that can be deleted. Anything a new reader would trip on.

## Findings

Write each as: `file:line`, what breaks, the input that breaks it, and a level (blocks, should fix, note). A finding with no concrete failing input is a question. Settle it by writing the test. Blocking findings get a red test and a fix through the score keeper. Do not argue a finding away without evidence, and do not accept one without it.

## Rounds

One more full round after the first round's findings are handled. Then one small check of the fix commits only. Then a hard stop: what is left goes to the tracker. A finding that repeats a rejected one gets the earlier evidence, not a new debate. A finding that is a coverage gap, not a bug, still gets its test.

## Earlier slices

A later slice can break an earlier one. After the last change, run every earlier slice's tests and every gate again. A proof made before a later change is stale.

## Before you say done

- Is any acceptance criterion met only on paper?
- Did any check pass without running a case?
- Is there a PASS anywhere that no command produced in this run?
- What is the first thing that will break in real use, and is there a test for it?
