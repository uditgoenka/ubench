"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"

const LINKS = [
  { href: "/", label: "Home" },
  { href: "/skills", label: "Skills" },
  { href: "/docs", label: "Docs" },
  { href: "/guide", label: "Guide" },
  { href: "/example", label: "Example" },
  { href: "/slop", label: "Slop" },
  { href: "/benchmark", label: "Benchmark" },
]

const current = { "aria-current": "page", "data-active-nav": true } as const

type Item = { href: string; label: string; on: boolean }

const NavLink = ({ href, label, on }: Item) => (
  <Link href={href} {...(on ? current : {})}>
    {label}
  </Link>
)

export function NavLinks() {
  const path = usePathname()
  return (
    <nav className="nav" aria-label="Main">
      {LINKS.map((l) => (
        <NavLink key={l.href} {...l} on={path === l.href} />
      ))}
    </nav>
  )
}
