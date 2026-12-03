import { SITE } from "../content"
import { pageUrl } from "../agent/markdown"
import { PAGES, PAGE_KEYS, UPDATED } from "../page-data"

export const dynamic = "force-static"

const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")

export function GET() {
  const keys = [...PAGE_KEYS].sort((a, b) => UPDATED[b].localeCompare(UPDATED[a]))
  const items = keys.map((k) =>
    [
      "<item>",
      "<title>" + esc(PAGES[k].title) + "</title>",
      "<link>" + pageUrl(k) + "</link>",
      '<guid isPermaLink="true">' + pageUrl(k) + "</guid>",
      "<description>" + esc(PAGES[k].description) + "</description>",
      "<pubDate>" + new Date(UPDATED[k]).toUTCString() + "</pubDate>",
      "</item>",
    ].join(""),
  )
  const xml =
    '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>' +
    "<title>ubench</title><link>" + SITE + "</link><description>" + esc(PAGES.home.description) + "</description>" +
    '<atom:link href="' + SITE + '/rss.xml" rel="self" type="application/rss+xml"/>' +
    "<lastBuildDate>" + new Date(UPDATED[keys[0]]).toUTCString() + "</lastBuildDate>" +
    items.join("") + "</channel></rss>\n"
  return new Response(xml, { headers: { "Content-Type": "application/rss+xml; charset=utf-8" } })
}
