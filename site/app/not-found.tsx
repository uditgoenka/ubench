import type { Metadata } from "next"
import Link from "next/link"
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

function Art() {
  return (
    <svg
      className="nf-art"
      viewBox="0 0 360 260"
      role="img"
      aria-label="A check list with one failed row"
    >
      <rect className="nf-card" x="1" y="1" width="358" height="258" rx="8" />
      <g className="nf-row">
        <circle cx="34" cy="52" r="9" />
        <path d="M29.5 52l3.2 3.2 6-6.4" />
        <rect x="58" y="46" width="150" height="12" rx="6" />
      </g>
      <g className="nf-row">
        <circle cx="34" cy="100" r="9" />
        <path d="M29.5 100l3.2 3.2 6-6.4" />
        <rect x="58" y="94" width="210" height="12" rx="6" />
      </g>
      <g className="nf-row nf-bad">
        <circle cx="34" cy="148" r="9" />
        <path d="M30 144l8 8m0-8l-8 8" />
        <rect x="58" y="142" width="120" height="12" rx="6" />
      </g>
      <text className="nf-count" x="24" y="222">
        page problems: 1
      </text>
    </svg>
  )
}

function Actions() {
  return (
    <div className="nf-actions">
      <Link href="/#install" className="cta-btn">
        Install ubench <span aria-hidden="true">&rarr;</span>
      </Link>
      <Link href="/" className="text-link">
        Back to home
      </Link>
    </div>
  )
}

function Places() {
  return (
    <section className="wrap nf-places" aria-label="Pages that exist">
      {PLACES.map(([href, name, line]) => (
        <Link key={href} href={href} className="nf-place" data-notfound-link>
          <strong>{name}</strong>
          <span>{line}</span>
        </Link>
      ))}
    </section>
  )
}

export default function NotFound() {
  return (
    <div className="nf" data-notfound>
      <section className="wrap nf-top">
        <div>
          <p className="nf-code">Error 404</p>
          <h1>This page is not here.</h1>
          <p className="lede">
            The link is old, or the address has a typing mistake. ubench is still one command away.
          </p>
          <Actions />
          <Code code="npx skills add uditgoenka/ubench" />
        </div>
        <Art />
      </section>

      <Places />

      <Sponsor />
    </div>
  )
}
