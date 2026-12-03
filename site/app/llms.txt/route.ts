import { body } from "../agent/markdown"
import { SITE } from "../content"
import { PAGES, PAGE_KEYS } from "../page-data"

export const dynamic = "force-static"

export function GET() {
  const lines = [
    "# ubench",
    "",
    "> " + PAGES.home.description,
    "",
    "Every page is also served as Markdown. Search the site with GET " + SITE + "/.well-known/search?q={query}.",
    "",
    "## Pages",
    "",
    ...PAGE_KEYS.map((k) => "- [" + PAGES[k].name + "](" + SITE + PAGES[k].md + "): " + PAGES[k].description),
    "",
    "## Optional",
    "",
    "- [Everything in one file](" + SITE + "/llms-full.txt): all pages as Markdown.",
    "- [Source code](https://github.com/uditgoenka/ubench)",
    "",
  ]
  void body
  return new Response(lines.join("\n"), { headers: { "Content-Type": "text/plain; charset=utf-8" } })
}
