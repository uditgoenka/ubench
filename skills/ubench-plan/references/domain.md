# Words and decision records

## Grill the plan against the code and the docs

For each important noun and verb in the brief and the decisions:

1. Search the code and the docs for it. Does the code use the same word for the same thing?
2. One word with two meanings: split it into two terms. Two words with one meaning: pick one and list the other under "avoid".
3. The plan says something the code contradicts: stop and raise it in the next question round. Quote both.
4. Sharpen fuzzy words ("account", "active", "done") with one example and one counter-example.

Update the glossary the moment a term settles, not at the end.

## Glossary (`03-glossary.md`)

```
## Order
A customer's request to buy, from first save to payment or cancel.
Not: a cart (nothing is saved yet).
Avoid: purchase, transaction.
In code: Order (src/domain/order).
```

- One meaning per term. One or two sentences. Words the business uses, not class names.
- When the same word means different things in different parts of the product, make one section per part and name it. Each part is a bounded context: say which context owns which data, and how contexts talk (a call or an event).
- Names in code, tests, stories and tasks use glossary words. A new word in a later phase goes into the glossary first.

## Decision records (ADR)

Write an ADR only when all three are true:

1. **Hard to reverse**: changing it later costs real work or data.
2. **Surprising without context**: a new reader would ask why.
3. **A real trade-off**: a serious alternative was on the table and lost.

Anything less stays a line in `02-decisions.md`. An undecided question is never an ADR. It is an `open` item with an owner.

File: `07-adr/0001-short-title.md`, numbered in order.

```
# 1. Events between billing and shipping
Status: accepted
Context: the force that made this a question. Two or three lines.
Decision: what we do.
Alternatives: what lost, and why.
Consequences: what gets easier, what gets harder, what fails first.
Proof: the check that shows the decision still holds (a boundary check, a test).
```

The architecture style gets an ADR. So does every "may use" border that is not obvious. A changed decision gets a new ADR that names the one it replaces. Old records are not edited.
