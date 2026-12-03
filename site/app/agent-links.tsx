"use client"
import { usePathname } from "next/navigation"
import icons from "./data/icons.json"

const mdPath = (p: string) => (p === "/" ? "/index.md" : p.replace(/\/$/, "") + ".md")

export const AgentLinks = () => {
  const path = usePathname() ?? "/"
  const known = ["/", "/skills", "/docs", "/guide", "/slop", "/benchmark"].includes(path)
  const links = [
    { href: "/llms.txt", label: "llms.txt for AI agents", icon: icons.llms },
    ...(known ? [{ href: mdPath(path), label: "This page as Markdown", icon: icons.markdown }] : []),
    { href: "/sitemap.xml", label: "Sitemap", icon: icons.sitemap },
    { href: "/rss.xml", label: "RSS feed", icon: icons.rss },
  ]
  return (
    <nav className="foot-agents" aria-label="For AI agents and feeds">
      {links.map((l) => (
        <a key={l.href} href={l.href} aria-label={l.label} title={l.label}>
          <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
            <path d={l.icon} />
          </svg>
        </a>
      ))}
    </nav>
  )
}
