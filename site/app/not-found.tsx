import type { Metadata } from "next"
import Link from "next/link"
import { Button } from "@ui-sdk/react/button"
import { Code } from "./code"
import "./hero.css"
import "./not-found.css"
import { Sponsor } from "./sponsor"

export const metadata: Metadata = { title: "Page not found" }

const PLACES = [
  ["/", "Home", "What ubench is, in one screen."],
  ["/skills", "Skills", "The four skills and their phases."],
  ["/docs", "Docs", "Every script and what it checks."],
  ["/guide", "Guide", "Your first run, step by step."],
]

const ROWS = [
  { y: 52, w: 150, mark: "M29.5 52l3.2 3.2 6-6.4", cls: "nf-row" },
  { y: 100, w: 210, mark: "M29.5 100l3.2 3.2 6-6.4", cls: "nf-row" },
  { y: 148, w: 120, mark: "M30 144l8 8m0-8l-8 8", cls: "nf-row nf-bad" },
]

const artRow = (r: (typeof ROWS)[number]) => (
  <g key={r.y} className={r.cls}>
    <circle cx="34" cy={r.y} r="9" />
    <path d={r.mark} />
    <rect x="58" y={r.y - 6} width={r.w} height="12" rx="6" />
  </g>
)

function Art() {
  return (
    <svg
      className="nf-art"
      viewBox="0 0 360 260"
      role="img"
      aria-label="A check list with one failed row"
    >
      <rect className="nf-card" x="1" y="1" width="358" height="258" rx="8" />
      {ROWS.map(artRow)}
      <text className="nf-count" x="24" y="222">
        page problems: 1
      </text>
    </svg>
  )
}

function Actions() {
  return (
    <div className="nf-actions">
      <Button className="cta-btn" render={<Link href="/#install" />}>
        Install ubench <span aria-hidden="true">&rarr;</span>
      </Button>
      <Link href="/" className="text-link">
        Back to home
      </Link>
    </div>
  )
}

const place = ([href, name, line]: string[]) => (
  <Link key={href} href={href} className="nf-place" data-notfound-link>
    <strong>{name}</strong>
    <span>{line}</span>
  </Link>
)

function Places() {
  return (
    <section className="wrap nf-places" aria-label="Pages that exist">
      {PLACES.map(place)}
    </section>
  )
}

const Pitch = () => (
  <div>
    <p className="nf-code">Error 404</p>
    <h1>This page is not here.</h1>
    <p className="lede">
      The link is old, or the address has a typing mistake. ubench is still one command away.
    </p>
    <Actions />
    <Code code="npx skills add uditgoenka/ubench" />
  </div>
)

export default function NotFound() {
  return (
    <div className="nf" data-notfound>
      <section className="wrap nf-top">
        <Pitch />
        <Art />
      </section>

      <Sponsor />

      <Places />
    </div>
  )
}
