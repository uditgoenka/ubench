# Quality gate

Order: tests and types green first, then format, lint and shape. Only files this run touched. Behaviour must not move, so every step is `climb.py try NAME "..." --fix`.

## 1. Format, lint and types

For JavaScript and TypeScript: `oxlint` with the strict shared preset `@cloudflare/oxlint-config`, `tsrs` for types, and `oxfmt` for formatting. Do not add a second linter, type checker or formatter next to them. For other languages use the repo's own formatter, linter and type checker with the same rules below.

Setup, for a new project or when one of these tools is missing. Do not ask first, unless the repo already has another linter, formatter or type checker (formal-checks.md, Missing tools):

1. `npm view @cloudflare/oxlint-config version peerDependencies engines`, `npm view oxlint version` and `npm view oxfmt version`. Install the preset, `oxlint`, `tsrs` and `oxfmt` as dev dependencies: the newest versions the preset allows, and no older than `oxlint` 1.96.0 and `oxfmt` 0.81.0.
2. `oxlint.config.ts`:

```ts
import cloudflare from '@cloudflare/oxlint-config'
import { defineConfig } from 'oxlint'

export default defineConfig({
  extends: [cloudflare],
  env: cloudflare.env,
  ignorePatterns: cloudflare.ignorePatterns,
})
```

3. Run `oxfmt --check .`, then `oxlint .`, then `oxlint --type-aware .`, then `tsrs --noEmit --fast`. A linter does not report compiler errors, so the type check always runs too.
4. A type checker can stop at the first syntax error and then report too few type errors. Clear every syntax error before you trust a type count.

`oxfmt` reads `.oxfmtrc.json`; `oxfmt --init` writes one. A repo that has another formatter: `oxfmt --migrate=prettier` (or `biome`) carries its settings over, then one commit that only formats, so later diffs stay readable. A formatter upgrade can move output, so it also gets its own commit.

The preset makes every rule an error. The main ones: strict equality. No non-null `!`. No unsafe `any` flow (assign, call, member, return, argument). No unchecked type assertion. Every `switch` covers every case. No floating or misused promise. `unknown` in catch. Type-only imports. No `@ts-ignore`, and `@ts-expect-error` needs a reason. No eval. Throw only errors. No console in product code. Test files relax a few.

An existing repo that fails many rules on the first run:

1. One baseline commit: preset on, each newly failing rule switched off by name. Lint passes.
2. Then one rule per commit: switch it on and fix every hit, or keep it off with a written reason, for the smallest path.
3. Never switch a rule off to get a diff through. A one-line disable carries its reason on the same line.

## 2. Shape

`python3 $S/scan.py shape FILE...` on the touched files. It reads layout only, so it works in any language. Target: `shape problems: 0`.

| Kind | Means | Fix |
|---|---|---|
| `deep_nesting` | five or more levels | guard clause, early return, flat helper |
| `dense_line` | long line, nested ternary, packed statements | split it, name the middle value |
| `cramped_layout` | 20 or more lines with no blank line | group the steps |
| `duplicate_block` | the same 4 lines again, even with new names | one helper |
| `repetitive_structure` | 4 or more branches that test one value | lookup table |
| `comment_echo` | a comment that repeats code, stands in for code, or is dead code | delete it |

- At most two passes per file. Then stop and list what is left.
- Skip a finding when the fix would change behaviour, fight the linter or formatter, or break an idiom of the language (a data table, a generated file, a long literal). Report each skip with its reason.
- The scan helps a reader. It is not the goal: never pad code with blank lines, cut one line into worse lines or rename things to dodge it.
- A file this run did not touch is out of scope.

## 3. Record

Add one gate each for format, lint, types and shape to `GATES.md`, with the command as `RUN` and its clean output as `WANT`.
