import { NextResponse, type NextRequest } from "next/server"
import { queryFromBody, searchResponse } from "./app/agent/search"

// Next route handlers do not accept the QUERY method, so answer it here.
export async function proxy(req: NextRequest) {
  if (req.method === "QUERY") return searchResponse(await queryFromBody(req))
  return NextResponse.next()
}

export const config = { matcher: "/.well-known/search" }
