# Question rounds

Goal: no decision is left to chance, and the user spends as few turns as possible.

## Design tree

Write the decisions as a tree in `02-decisions.md`. A node is one decision. A child depends on its parent's answer. The **frontier** is every open node whose parents are settled.

## Sort every node: fact or decision

- **Fact**: the answer exists in code, docs, data or a tool. Look it up now, inline. Record the answer and where you found it. Never put a fact in front of the user.
- **Decision**: only the user can choose. It goes in the next round.
- A fact you cannot look up becomes `unverified`, with the reason. It stays visible until it is settled.

## A round

Ask the whole frontier at once, numbered:

```
3. Where do refunds over the limit go?   [impact: high] [confidence: medium]
   a) Manager queue (recommended): matches how approvals work today (src/approvals).
   b) Auto-reject.
   c) Something else.
   Depends on: F2 (the limit is stored per account), verified.
```

- Every question carries a recommended answer and its reason in one line.
- Mark impact (high: hard to undo or seen by users; low: easy to change) and your confidence. High impact goes first.
- Never build a recommendation on an unverified fact. Verify first, or write "depends on F4, not verified" and give no recommendation.
- Three to eight questions a round. Fewer when all are high impact.
- Offer the short reply form: `1a 2b 3: <words>`.
- "Accept all recommended" counts only as those words from the user. A bare "yes" or "ok" to a batch accepts nothing: ask which answers it covers.

## After the answers

- Record each answer with its number and who decided.
- A skipped question stays on the frontier. A partly answered round is not a finished round.
- Answers open new nodes. Look up their facts, then ask the new frontier.
- A contradiction between two answers, or between an answer and the code, goes to the top of the next round with both sides quoted.

## Stop rule

Stop only when all three hold: the frontier is empty; no fact is `unverified` (or the user accepted that risk by name); every acceptance criterion in the brief traces to a decision. Then say: "N decisions made, M facts verified, none open."

## Pressure tests

Use these to find nodes the tree is missing.

- Walk one concrete scenario end to end: "A user does X at 23:59 and the job runs at 00:00. What do they see?"
- For each stateful thing: what are its states, who may move it, and what happens on a second click, a retry, two actors at once, a crash in the middle?
- For each outside system: what if it is slow, down, or answers twice?
- For each number: where does the limit come from, and what happens at the limit plus one?
- For each word used two ways: which meaning? (This feeds the glossary.)
- For each "always" and "never": write it down. It becomes an invariant and a test.
- For each role: what must this role never see or do?
- For old data: what do records made before this change look like after it?

## Decisions file

```
## D7: Refunds over the limit go to the manager queue
Status: decided | open (owner: <who>) | unverified fact
Answer: <the choice>      Decided by: <who>
Why: <one or two lines>
Ruled out: auto-reject, because <reason>
```

Never write `decided` for something nobody decided. An undecided item is `open` with an owner.
