import { mdResponse, keyFor } from "../../agent/markdown"
import { PAGE_KEYS } from "../../page-data"

export const dynamic = "force-static"
export const generateStaticParams = () => PAGE_KEYS.map((k) => ({ page: k === "home" ? "index" : k }))

export async function GET(_req: Request, ctx: { params: Promise<{ page: string }> }) {
  const key = keyFor((await ctx.params).page)
  return key ? mdResponse(key) : new Response("Not found", { status: 404 })
}
