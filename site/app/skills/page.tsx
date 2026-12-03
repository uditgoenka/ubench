import { alternates } from "../page-data"
import type { Metadata } from "next"
import Link from "next/link"
import { Button } from "@ui-sdk/react/button"
import { Code } from "../code"
import { SITE, skills, OG_IMAGES, type Skill } from "../content"
import "../hero.css"
import { Phases } from "../home-sections"
import { JsonLd } from "../json-ld"
import { PageHead } from "../page-head"

const title = "The four ubench skills"
const description =
  "What ubench-plan, ubench-build, ubench-bug-hunter and ubench-convert do, phase by phase, and what each one leaves on disk."

export const metadata: Metadata = {
  title,
  description,
  alternates: alternates("skills"),
  openGraph: { title, description, url: "/skills", images: OG_IMAGES },
}

const LD = {
  "@context": "https://schema.org",
  "@type": "ItemList",
  name: title,
  itemListElement: skills.map((s, i) => ({
    "@type": "ListItem",
    position: i + 1,
    name: s.name,
    url: SITE + "/skills#" + s.name,
  })),
}

const card = (s: Skill) => (
  <article key={s.name} id={s.name} className="skill-card" data-skill-card={s.name}>
    <header className="skill-card-head">
      <p className="try-verb">{s.verb}</p>
      <h2>
        <code>{s.name}</code>
      </h2>
    </header>
    <p className="skill-card-line">{s.line}</p>
    <Phases list={s.phases} />
    <ul className="points">
      {s.leaves.map((l) => (
        <li key={l}>{l}</li>
      ))}
    </ul>
    <Code code={s.prompt} />
  </article>
)

export default function Skills() {
  return (
    <>
      <JsonLd data={LD} />
      <PageHead
        n="Skills"
        title="Four skills, one rule: a script decides when it is done"
        lede="Use them alone or in a chain. Plan hands to build. Convert hands to plan, then build."
      />
      <section className="wrap sec">
        <div className="skill-grid">{skills.map(card)}</div>
      </section>
      <section className="wrap sec page-next">
        <h2>Not sure where to start?</h2>
        <p className="lede">The guide walks one feature through all four skills.</p>
        <div className="hero-actions">
          <Button className="cta-btn" render={<Link href="/guide" />}>
            Open the guide <span aria-hidden="true">→</span>
          </Button>
        </div>
      </section>
    </>
  )
}
