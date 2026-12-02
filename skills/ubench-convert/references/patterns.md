# Pattern catalog

A menu, not a checklist. Each pattern is a cost. Name the forces first (see the architecture reference), then mark each row `chosen`, `rejected` or `not relevant` in `03-patterns.md`, with one line of reason from this codebase. Most codebases need four to seven. Choosing more than that needs a force for each one.

## Structure

| pattern | choose when | fails first when |
|---|---|---|
| Layered (n-layer) | thin rules, one team, store and show | rules grow thick and leak into handlers |
| Monolith, one deploy | one product, one team | two teams wait on each other's release |
| Modular monolith | one deploy, clear areas, a few teams | modules read each other's tables |
| Vertical slices | features change alone, layers add ceremony | slices copy the same rule |
| Clean or onion core | rules must not know the framework | the core is a pass-through with no rules |
| Ports and adapters | many outside systems, tests without infrastructure | each port has one adapter forever |
| Plug-in core (microkernel) | one stable core, many optional parts | plug-ins need each other |
| Microservices | teams need separate deploy and scale, borders proven | borders are guessed |
| Serverless functions | spiky or idle load, small operations team | flows run long or chain |
| Pipeline (pipes and filters) | data moves in stages | stages share hidden state |

## Domain

| pattern | choose when | fails first when |
|---|---|---|
| Domain-driven design, bounded contexts | one word means two things in two areas | the data is plain store and show |
| Aggregate | several records must be right together | the aggregate grows to hold the whole table |
| Repository | rules must not know the query language | it mirrors the table one to one and adds nothing |
| Anti-corruption layer | an outside model is ugly or unstable | the outside model is already yours |
| Domain events | one fact causes many reactions | the caller needs the answer now |
| Rules as named objects (specification, policy) | one rule is used in many places | the rule has one user |

## State

| pattern | choose when | fails first when |
|---|---|---|
| Explicit state machine, one owner function | a thing has a status and many writers | never: this one is the default for every stateful thing |
| Shadow, then enforce | a writer moves behind the owner in a live system | the shadow log is never read |
| Saga or process manager | one job spans several owners | steps cannot be undone or resumed |
| Outbox | an event must match a database write | the consumer is not safe to run twice |
| Idempotent consumer | a message can arrive twice | the key is not stable |
| Event sourcing | the history is the product | only the current value is needed |
| Split read and write models | reads and writes differ much in shape or load | one model does not hurt yet |

## Change without a stop

| pattern | choose when | fails first when |
|---|---|---|
| Strangler | a big area is replaced piece by piece | the old path is never removed |
| Branch by abstraction | one part is swapped while the trunk ships | the abstraction stays after the swap |
| Expand, then contract | a schema or contract changes under live traffic | the contract step is skipped |
| Feature flag | new and old must both run for a short time | the flag never dies |
| Characterisation test (pin) | code moves and nobody knows all its rules | the pin tests internals, not output |

## Edges

| pattern | choose when | fails first when |
|---|---|---|
| Gateway or backend per client | clients need different shapes of the same data | it starts to hold rules |
| Timeout, retry, circuit breaker | an outside system fails or slows | retries have no idempotency key |
| Cache beside the owner | reads are hot and may lag | nobody owns the invalidation |
| One-way data flow in the screen | screen state has many writers | state is copied from the server and drifts |

## How to choose

1. Write the forces. A pattern with no force is rejected.
2. Start from what the code is today. The cheapest target keeps the deploy shape and fixes the borders inside it.
3. Prefer a pattern that deletes code over one that adds a layer.
4. For each chosen pattern write its proof: the command that shows it holds (boundary check, machine check, a test).
5. For each rejected pattern write the force that would bring it back.
