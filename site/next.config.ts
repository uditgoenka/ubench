import type { NextConfig } from "next"

const PAGES = "skills|docs|guide|example|slop|benchmark"
const MD = [{ type: "header" as const, key: "accept", value: "(.*)text/markdown(.*)" }]

const config: NextConfig = {
  poweredByHeader: false,
  async rewrites() {
    return {
      beforeFiles: [
        { source: "/", has: MD, destination: "/md/index" },
        { source: `/:page(${PAGES})`, has: MD, destination: "/md/:page" },
        { source: `/:page(index|${PAGES}).md`, destination: "/md/:page" },
      ],
      afterFiles: [],
      fallback: [],
    }
  },
  async headers() {
    return [
      {
        source: "/",
        headers: [
          { key: "Vary", value: "Accept" },
          { key: "Link", value: '</index.md>; rel="alternate"; type="text/markdown", </llms.txt>; rel="describedby"; type="text/plain", </sitemap.xml>; rel="sitemap"' },
        ],
      },
      { source: `/:page(${PAGES})`, headers: [{ key: "Vary", value: "Accept" }] },
    ]
  },
}

export default config
