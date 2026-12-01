# Architecture: pick it, write it down, check it

Pick the simplest style that carries the real forces. A style is a cost. Pay only for what the product needs.

## 1. Name the forces first

Write these in the plan before you name a style. Look them up or ask; do not guess.

- Teams: how many ship this, and must they deploy apart?
- Load: steady, spiky, or mostly idle? Read-heavy or write-heavy?
- Rules: thin (store and show) or thick (many rules, many states)?
- Consistency: which facts must be right at once, and which may lag?
- Outside systems: how many, and how often do they change or fail?
- Operations: who runs it at night, and with what skill?
- Existing repo: what style does the code use today?

## 2. Styles

| style | choose when | cost you pay | fails first when |
|---|---|---|---|
| Layered (n-layer) | rules are thin, one team, mostly store and show | rules drift into handlers and queries | the rules grow thick |
| Monolith, modular monolith | one product, one deploy, a few teams. The default | discipline at module borders | modules read each other's tables |
| Domain-driven design | thick rules, words mean different things in different areas | modelling time, more types | used on plain store-and-show data |
| Ports and adapters | the core must outlive frameworks, many outside systems, tests without infrastructure | more interfaces | a port has one adapter forever and nothing swaps |
| Event-driven | one fact causes many reactions, slow work, audit trail | lag, ordering, duplicates, harder debugging | the caller needs the answer now |
| Split read and write models | reads and writes have very different shapes or load | two models to keep in step | added before one model hurts |
| Event sourcing | the history is the product | replay, versioned events | you only need the current value |
| Microservices | several teams need separate deploy and scale, and the borders are already proven | network, split data, heavy operations | borders are guessed, so every change touches three services |
| Serverless | spiky or idle load, glue between events, small operations team | cold starts, time limits, state lives elsewhere | flows run long or call each other in chains |
| Pipeline or batch | data moves in stages with clear inputs and outputs | reruns, partial failure | stages share hidden state |

Styles combine. Say the combination out loud, for example: modular monolith, domain-driven design inside the thick modules, ports and adapters at the edges, events between modules. Start with fewer parts; split later when a force demands it.

## 3. Rules that hold in every style

- Dependency direction: code points inward, toward the rules. Rules never import delivery or infrastructure code.
- One owner per piece of data. Others ask the owner or listen to its events. No shared tables across borders.
- Every stateful thing has one state table and one owner function.
- Events are facts in past tense. Every consumer is idempotent. Say the order and duplicate guarantee you rely on. When an event must match a database write, write both in one atomic unit and publish after.
- Across services: a contract per call, timeouts, retries with an idempotency key, and a written answer to "what happens when step 2 of 3 fails?" (compensate or resume).
- Serverless functions keep no memory between calls, finish inside the time limit, and are safe to run twice.

## 4. Write it so a script can check it

In the architecture file add a table. Spell the path the way imports spell it.

```
## Layers
| layer | path | may use |
|---|---|---|
| domain | src/domain | nothing |
| application | src/application | domain |
| infrastructure | src/infrastructure | domain, application |
| delivery | src/api | application, domain |
```

Run `python3 scripts/arch.py check ARCHITECTURE.md ROOT`. It prints `boundary problems: N`. A missing folder, an unknown layer or an empty scan is a problem, not a pass. Before any code exists, run `python3 scripts/arch.py check ARCHITECTURE.md --plan`: it checks the table alone for unknown layers and dependency cycles. In a modular monolith list each module as a layer. In a service repo list the layers inside the service.

## 5. Proof for the chosen style

The script checks direction. Each style also needs its own proof. Put these in the test plan and the gate ledger.

| style | proof |
|---|---|
| Layered, ports and adapters | `arch.py check` reads 0. Core tests run with no database and no network |
| Monolith, modular monolith | `arch.py check` reads 0 with one layer per module. No query touches another module's table |
| Domain-driven design | each rule has a test at the owner of the data. Glossary words match the names in code |
| Event-driven | tests deliver each event twice and out of order. A property test shows the consumer is idempotent |
| Split models, event sourcing | rebuild the read side from the write side and compare |
| Microservices | a contract test per call. A test for the failed middle step. No shared database |
| Serverless | a cold run, a double run and a run at the time limit |
| Pipeline or batch | rerun a stage twice and compare the output |

## 6. Existing code

Find the style the repo uses today and follow it. A new feature fits the current style. Change the style only with a decision record that names the force that changed, and move one border at a time behind a boundary check that only tightens.
