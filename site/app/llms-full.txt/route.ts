import { body, pageUrl } from "../agent/markdown"
import { PAGE_KEYS } from "../page-data"

export const dynamic = "force-static"

export function GET() {
  const text = PAGE_KEYS.map((k) => "<!-- " + pageUrl(k) + " -->\n\n" + body(k)).join("\n---\n\n")
  return new Response(text, { headers: { "Content-Type": "text/plain; charset=utf-8" } })
}
