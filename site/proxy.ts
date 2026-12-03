import { NextResponse, type NextRequest } from "next/server"
import { queryFromBody, searchResponse } from "./app/agent/search"
import { PAGE_KEYS } from "./app/page-data"

const NAMES = PAGE_KEYS.filter((k) => k !== "home").join("|")
const KNOWN = new RegExp(
  "^/(|" + NAMES + "|(index|" + NAMES + ")\\.md|" +
  String.raw`md/[a-z]+|llms\.txt|llms-full\.txt|rss\.xml|sitemap\.xml|robots\.txt|icon\.svg|\.well-known\/search|\.well-known\/(ard|ai-catalog)\.json|\.well-known\/agent-skills\/.+)$`,
)

const NOT_FOUND_MD =
  "# Page not found\n\nThis page does not exist on ubench.dev.\n\n" +
  "- Site guide for agents: https://ubench.dev/llms.txt\n" +
  "- All pages: https://ubench.dev/sitemap.xml\n" +
  "- Search: https://ubench.dev/.well-known/search?q=your+words\n"

export async function proxy(req: NextRequest) {
  const path = req.nextUrl.pathname
  // Next route handlers do not accept the QUERY method, so answer it here.
  if (path === "/.well-known/search" && req.method === "QUERY") return searchResponse(await queryFromBody(req))
  // Agents asking for Markdown get a Markdown 404 instead of the HTML page.
  if ((req.headers.get("accept") ?? "").includes("text/markdown") && !KNOWN.test(path))
    return new Response(NOT_FOUND_MD, {
      status: 404,
      headers: { "Content-Type": "text/markdown; charset=utf-8", Vary: "Accept", "Cache-Control": "no-store" },
    })
  return NextResponse.next()
}

export const config = { matcher: "/((?!_next/|fonts/).*)" }
