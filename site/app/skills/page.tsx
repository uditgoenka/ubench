import type { Metadata } from "next"
import Link from "next/link"
import { Code } from "../code"
import { SITE, skills, OG_IMAGES } from "../content"
import { JsonLd } from "../json-ld"
import { Sponsor } from "../sponsor"

const title = "The four ubench skills"
const description =
  "What ubench-plan, ubench-build, ubench-bug-hunter and ubench-convert do, phase by phase, and what each one leaves on disk."

export const metadata: Metadata = {
  title,
  description,
  alternates: { canonical: "/skills" },
  openGraph: { title, description, url: "/skills", images: OG_IMAGES },
}

export default function Skills() {
  return (
    <>
      <JsonLd
        data={{
          "@context": "https://schema.org",
          "@type": "ItemList",
          name: title,
          itemListElement: skills.map((s, i) => ({
            "@type": "ListItem",
            position: i + 1,
            name: s.name,
            url: SITE + "/skills#" + s.name,
          })),
        }}
      />
      <section className="wrap page-head">
        <p className="eyebrow">Skills</p>
        <h1>Four skills, one rule: a script decides when it is done</h1>
        <p className="lede">
          Use them alone or in a chain. Plan hands to build. Convert hands to plan, then build.
        </p>
      </section>
      <Sponsor />
      {skills.map((s) => (
        <section key={s.name} id={s.name} className="wrap block skill">
          <div className="skill-head">
            <span className="verb">{s.verb}</span>
            <h2>
              <code>{s.name}</code>
            </h2>
          </div>
          <p className="lede">{s.line}</p>
          <ol className="skill-phases">
            {s.phases.map((p, i) => (
              <li key={p}>
                <span>{i + 1}</span>
                {p}
              </li>
            ))}
          </ol>
          <div className="split">
            <ul className="ticks">
              {s.leaves.map((l) => (
                <li key={l}>{l}</li>
              ))}
            </ul>
            <Code code={s.prompt} />
          </div>
        </section>
      ))}
      <section className="wrap block cta">
        <h2>Not sure where to start?</h2>
        <p className="muted">The guide walks one feature through all four skills.</p>
        <div className="actions">
          <Link href="/guide" className="btn primary">
            Open the guide
          </Link>
        </div>
      </section>
    </>
  )
}
