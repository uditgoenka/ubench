import { alternates } from "../page-data"
import type { Metadata } from "next"
import Link from "next/link"
import { Button } from "@ui-sdk/react/button"
import { Code } from "../code"
import { SITE, skills, OG_IMAGES, type Skill } from "../content"
import "../example/example.css"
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

const card = (s: Skill, i: number) => (
  <article key={s.name} id={s.name} className="pb-case" data-skill-card={s.name}>
    <div>
      <h3>
        <span className="pb-n">{String(i + 1).padStart(2, "0")}</span> <code>{s.name}</code>
      </h3>
      <p className="pb-story">
        {s.verb}. {s.line}
      </p>
      <Phases list={s.phases} />
      <ul className="points">
        {s.leaves.map((l) => (
          <li key={l}>{l}</li>
        ))}
      </ul>
    </div>
    <div data-prompt>
      <Code code={s.prompt} />
    </div>
  </article>
)

export default function Skills() {
  return (
    <>
      <JsonLd data={LD} />
      <PageHead
        n="Skills"
        title="Four skills. A script decides when each is done"
        lede="Use them alone or in a chain. Plan hands to build. Convert hands to plan, then build."
      />
      <div className="wrap pb">
        <div className="pb-part">
          <nav className="pb-side" aria-label="Skills">
            {skills.map((s) => (
              <a key={s.name} href={"#" + s.name}>
                {s.name}
              </a>
            ))}
          </nav>
          <div className="pb-content">
            <h2 className="pb-title">What each skill does</h2>
            <p className="pb-when">Phases in order, what it leaves on disk, and the prompt to start it.</p>
            <div className="pb-cases">{skills.map(card)}</div>
            <h3 className="pb-h3">Not sure where to start?</h3>
            <p className="pb-when">The guide walks one feature through all four skills.</p>
            <div className="hero-actions">
              <Button className="cta-btn" render={<Link href="/guide" />}>
                Open the guide <span aria-hidden="true">→</span>
              </Button>
            </div>
          </div>
        </div>
      </div>
    </>
  )
}
