# Deep thinking: depth pass, step-by-step, 25 options

## Depth pass (start of every run)

Aim for a deeper version of the task, not a bigger one. Same goal and scope, higher standard. Answer four questions in a few lines each, and be concrete: name the thing, not its category.

1. **What would a top professional in this field do here that was not asked for?** Two or three moves that separate expert work from competent work: state the decision the work serves, reproduce before fixing, check the base rate, write the counter-case.
2. **What is the rawest material to start from?** The data, not the chart. The logs and the code, not the bug report. The real stored values, not the schema. Say where it lives.
3. **Which specific methods and tools fit?** Named techniques and commands, and why each fits this task.
4. **What, other than you or the user, would show the result is right?** A test, a reproduction, a measurement, a model check, a real user action. Say what counts as pass and as fail.

Then restate the task in two or three lines that ask for exactly that, and fold the answers into the brief, the gates and the test plan. Drop any idea that makes the job larger instead of better. If you do not know the field well enough to answer, say so and look it up.

## Step-by-step thinking

Use for a hard design fork, a bug with no clear cause, or a plan that keeps changing.

- Number each thought. One step, one claim.
- Start with a guess of how many steps you need and change it as you learn.
- Mark a thought as a **revision** of an earlier one when new evidence breaks it. Do not defend the old thought.
- **Branch** when two paths are both live. Follow each a few steps, then cut one with a reason.
- State a hypothesis, then name the one check that would kill it, then run that check.
- Stop when the next step is an action, not another thought.

## 25 options (when stuck)

Trigger: three lost tries in a row on one check (the score keeper prints `STUCK`), the same fix failing twice, or a critical choice with no clear winner.

1. Write the problem in one line and the constraint that makes it hard.
2. List 25 options, one line each. Force range: the obvious, the opposite, delete the feature, move the work to another layer, change the data shape, change the order of steps, use what the platform already does, split it, merge it, do it later, do it never.
3. Ask each of these of the best few, and of combinations of them:
   - Is this the most ideal solution?
   - Is there something better?
   - Is this world class?
   - Will this make the result 100x better, or only a little?
4. Combine the parts that survive into one option. Name its load-bearing assumption and what would fail first.
5. Write one check that would prove it wrong. Run that first.

Keep the list out of the plan files. Record only the chosen option and the reason the runners-up lost.
