"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { useLayoutEffect, useRef } from "react"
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

// The indicator only re-measures on a full load, so a client-side route change left it under the old link.
const useLineFollowsPath = (path: string) => {
  const nav = useRef<HTMLElement>(null)
  useLayoutEffect(() => {
    const line = nav.current?.querySelector<HTMLElement>(".nav-line")
    const link = nav.current?.querySelector<HTMLElement>('[aria-current="page"]')
    const box = line?.offsetParent ?? line?.parentElement
    if (!line || !link || !box) return
    const a = link.getBoundingClientRect()
    const b = box.getBoundingClientRect()
    line.style.setProperty("--active-item-left", a.left - b.left - box.clientLeft + "px")
    line.style.setProperty("--active-item-width", a.width + "px")
    line.setAttribute("data-visible", "")
  }, [path])
  return nav
}

export function NavLinks() {
  const path = usePathname()
  const nav = useLineFollowsPath(path)
  return (
    <NavigationMenu ref={nav} className="nav" aria-label="Main">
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
