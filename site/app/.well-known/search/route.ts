import { queryFromBody, searchResponse } from "../../agent/search"

export const dynamic = "force-dynamic"

export function GET(req: Request) {
  return searchResponse(new URL(req.url).searchParams.get("q"))
}

export async function POST(req: Request) {
  return searchResponse(await queryFromBody(req))
}
