"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import {
  NavigationMenu,
  NavigationMenuIndicator,
  NavigationMenuItem,
  NavigationMenuLink,
  NavigationMenuList,
} from "@ui-sdk/react/navigation-menu"

const LINKS = [
  { href: "/", label: "Home" },
  { href: "/skills", label: "Skills" },
  { href: "/docs", label: "Docs" },
  { href: "/guide", label: "Guide" },
  { href: "/example", label: "Example" },
  { href: "/slop", label: "Slop" },
  { href: "/benchmark", label: "Benchmark" },
]

export function NavLinks() {
  const path = usePathname()
  return (
    <NavigationMenu className="nav" aria-label="Main">
      <NavigationMenuList className="nav-list">
        {LINKS.map((l) => (
          <NavigationMenuItem key={l.href}>
            <NavigationMenuLink render={<Link href={l.href} />} current={path === l.href}>
              {l.label}
            </NavigationMenuLink>
          </NavigationMenuItem>
        ))}
      </NavigationMenuList>
      <NavigationMenuIndicator className="nav-line" />
    </NavigationMenu>
  )
}
