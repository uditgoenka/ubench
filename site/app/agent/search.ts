import { PAGES, PAGE_KEYS } from "../page-data"
import { body, pageUrl } from "./markdown"

type Hit = { title: string; url: string; text: string; score: number }

const words = (s: string) => s.toLowerCase().match(/[a-z0-9.\-]+/g) ?? []
const slug = (h: string) => h.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "")

const sections = () =>
  PAGE_KEYS.flatMap((k) =>
    body(k)
      .split(/\n(?=## )/)
      .map((chunk, i) => {
        const head = chunk.match(/^#{1,2} (.+)$/m)?.[1] ?? PAGES[k].title
        return { title: PAGES[k].name + ": " + head, url: pageUrl(k) + (i ? "#" + slug(head) : ""), text: chunk }
      }),
  )

export const search = (query: string, limit = 8): Hit[] => {
  const terms = [...new Set(words(query))]
  if (!terms.length) return []
  return sections()
    .map((s) => {
      const hay = words(s.title + " " + s.text)
      const title = words(s.title)
      let score = 0
      for (const t of terms) score += hay.filter((w) => w === t || w.startsWith(t)).length + 3 * title.filter((w) => w.startsWith(t)).length
      if (s.text.toLowerCase().includes(query.toLowerCase())) score += 5
      return { ...s, score }
    })
    .filter((s) => s.score > 0)
    .sort((a, b) => b.score - a.score)
    .slice(0, limit)
}

const excerpt = (t: string) => t.replace(/^#{1,3} .+$/gm, "").replace(/\s+/g, " ").trim().slice(0, 280)

export const searchMarkdown = (query: string) => {
  const hits = search(query)
  const out = ["# Search results for: " + query, ""]
  if (!hits.length) out.push("No results.")
  hits.forEach((h, i) => out.push(i + 1 + ". [" + h.title + "](" + h.url + ")", "   Score: " + h.score, "   " + excerpt(h.text), ""))
  return out.join("\n")
}

const MD = { "Content-Type": "text/markdown; charset=utf-8", "Cache-Control": "no-store" }
export const searchResponse = (query: string | null) =>
  query && query.trim()
    ? new Response(searchMarkdown(query.trim()), { headers: MD })
    : new Response("# Missing query\n\nAdd ?q=your words.\n", { status: 400, headers: MD })

export const queryFromBody = async (req: Request) => {
  const raw = (await req.text()).trim()
  if ((req.headers.get("content-type") ?? "").includes("json")) {
    try {
      const v = JSON.parse(raw) as { q?: unknown; query?: unknown }
      return String(v.q ?? v.query ?? "")
    } catch {
      return ""
    }
  }
  return raw
}
