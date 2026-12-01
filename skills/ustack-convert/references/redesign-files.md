# Files in architecture-redesign/

First `00-scope.md`: the root, what is out of scope, the exact measure commands. It is locked when the score starts. Then six files, written in order. `gates.py redesign FOLDER` prints `redesign problems: N`: one per missing file, per problem in the target table, and per core issue with no evidence.

## 01-inventory.md

Areas, public surface, import graph notes, files that change together, stateful things, outside systems. Then a `## Numbers` table: metric, value, command.

## 02-core-issues.md

A table. The evidence column must hold at least one `path:line`.

```
| id | core issue | root cause | evidence | problems it explains |
|---|---|---|---|---|
| C1 | order status has five writers | no owner function | src/api/orders.py:88, src/jobs/retry.py:41 | late refunds, double emails |
```

Order the rows so a fix sits above the problems it removes. An issue nobody could show is listed apart as `unproven` with no id.

## 03-patterns.md

The forces, then every catalog row as chosen, rejected or not relevant with a one-line reason, then the decision log.

## 04-before-after.md

- `## Today`: the structure as it is, in a plain list or table. Do not call this table Layers.
- `## Layers`: the target table (layer, path, may use). The path is spelled the way imports spell it.
- `## Owners`: each stateful thing, its table file and its one owner function.
- `## Measured`: one row per run of the same commands.

```
| when | boundary problems | shape problems | security problems | lines |
|---|---|---|---|---|
| before | 41 | 212 | 6 | 48210 |
```

Run the boundary check with the repo root. A missing target folder counts as a problem: that is correct before the build, and it is the baseline.

## 05-kill-list.md

Each row: what, where, proof it is safe, the test that pins it.

- **Dead code**: no caller by search and, for dynamic use, by a run.
- **Copies**: the one home that stays.
- **Special cases**: fold into the rule, move to data, or keep with a reason.
- **Tests that guard nothing**: a test that cannot fail, repeats the code line for line, or is tied to internals. Prove it by breaking the code: if the test stays green, it goes. A test that pins real output stays.
- **Suppressions**: every lint or type suppression. Fix the cause and delete it, or keep it with one line of reason.
- **Comments**: delete what repeats the code, tells history or holds old code. A comment that claims a limit stays only with proof that the limit is outside our control.

Nothing leaves without its proof column filled. "Looks unused" is not proof.

## 06-roadmap.md

Areas in build order. Lowest risk and highest unlock first. Each row: area, the pin that must be green first, the pattern applied, the core issues closed, the expected lines removed.

The size aim is up to 50% fewer lines, in the same language, with the repo's lint, format and type rules still passing. Write the expected number per area. The real number is measured after each area. Shorter by tricks (dense lines, dropped checks, removed tests that pin behaviour) does not count and fails the shape gate.
