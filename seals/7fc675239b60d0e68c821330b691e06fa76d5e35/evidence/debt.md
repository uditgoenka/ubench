# Phase 6 zero-new-tech-debt
## Intended end state
Every public page has an HTML and a Markdown form from one source (page-data.ts + agent/markdown.ts); agents find them via llms.txt, sitemap, RSS, Link headers and a search endpoint.
## Real caller search
search()/searchResponse used by proxy.ts (QUERY) and .well-known/search route (GET/POST). mdResponse/keyFor used by md/[page] route. body() used by search and llms-full. Dead body import in llms.txt removed (climb llms-dead).
## Compatibility decision
No compatibility paths added; nothing retained. Unused import deleted.
## Shared-rule ownership
Page list and descriptions: page-data.ts only. Page names regex appears in next.config.ts PAGES and proxy.ts KNOWN; both derive from the same 6 fixed pages, small and checked by check-agents.py.
## Resulting product shape
Small route files, one helper module per concern (markdown, search), footer icons in agent-links.tsx.
## Verification
check-agents.py 151->0, check-ax-fixes.py 5->0, check-llms-dead.sh 2->0; tsc no errors; oxlint clean; browser check desktop + iPhone 14 with 0 console errors.
