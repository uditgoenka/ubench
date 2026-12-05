# Review evidence (HEAD after deploy-script fix)

## Phase 1 spec
Requested (user: "yes do all of them, then deploy"): ARD catalog - Present (gen-agent-files.mjs, /.well-known/ard.json + ai-catalog.json). plugin $schema - Present (.claude-plugin/plugin.json). "Free. No account. No keys." on docs page and /docs.md - Present. Brand keywords - Present (layout metadata + APP_LD). agent-skills index v0.2.0 with digests - Present. WebMCP tools - Present (search_docs, get_page_markdown in layout head). Extra: footer icon alignment (earlier user ask, same branch). Missing: [REDACTED]. Deferred by advisor/user: npm publish, NLWeb schemamap, modular llms.txt.

## Phase 4 regression
No test suite in repo (package_manager [REDACTED]). Regression evidence = both locked climb checks at HEAD:
```
gaps: [REDACTED]
missing: 0
misaligned: 0
```
Browser check: localhost:3997 home renders, footer aligned, ard/index/SKILL.md 200, Markdown Accept 200, console errors 0.

## Phase 5 review
No CRITICAL. WebMCP script is a fixed string (no user input), fetches only same-origin read-only paths. Generator reads repo files only. proxy KNOWN regex widened only to the new static paths. Found: deploy script ran generator twice (opennext build calls npm run build) - fixed in this commit.

## Phase 6 zero tech debt
End state: discovery files generated from the SKILL.md sources at build, never hand-copied, ignored in git. One owner: gen-agent-files.mjs. No compatibility shims, no dead code. Duplicate generator call removed. Intended flow verified by check-agent-ready.sh (builds, serves, checks digests against served bytes).

## Phase 9 adversarial
Concurrency: [REDACTED] (build-time script). Boundary: SKILL.md without description line would throw at build - all 4 have it; build fails loudly, not silently. State: digests computed from the same bytes written, so index cannot drift. Error path: fetch of missing page returns Markdown 404 text to the agent - informative, acceptable. Contract: ARD entries each have exactly one of url/data, identity https://ubench.dev. No confirmed bug.

## Phase 10 verification
Finding "duplicate generator run" - REAL_NON_BLOCKING, fixed at HEAD (package.json deploy). No other findings. CONFIRMED_PASS.

## Intended end state
Agent discovery files (skills index, ARD, ai-catalog) are generated at build from skills/*/SKILL.md and served from /.well-known; WebMCP tools registered from one inline string.

## Real caller search
gen-agent-files.mjs: only caller is package.json build. inline.webmcp: only layout.tsx. KNOWN regex: only proxy.ts. markdown.ts docsBody: callers search.ts, llms-full, md/[page], rss, sitemap - all read text only; one added line.

## Compatibility decision
No compatibility layer kept or added. No old paths removed.

## Shared-rule ownership
Skill list, digests and ARD entries have one owner: gen-agent-files.mjs. Generated outputs are git-ignored so no second copy exists.

## Resulting product shape
Same pages plus /.well-known/{ard.json,ai-catalog.json,agent-skills/*}; docs lede gains the Free line; meta keywords.

## Verification
check-agent-ready.sh missing: 0, check-footer-align.sh misaligned: 0 at HEAD; local browser check 200 on new paths.

