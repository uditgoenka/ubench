import type { Metadata } from "next"
import Link from "next/link"
import { Code } from "../code"
import { SITE, OG_IMAGES } from "../content"
import { JsonLd } from "../json-ld"
import { Sponsor } from "../sponsor"

const title = "ubench guide: one feature through all four skills"
const description =
  "A step-by-step walk from an idea to shipped, proven code with ubench: plan, build, hunt bugs and convert."

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: { canonical: "/guide" },
  openGraph: { title, description, url: "/guide", images: OG_IMAGES },
}

const steps = [
  {
    name: "Install once",
    text: "Pick one install way from the docs. The npx route is the quickest to try.",
    code: "npx skills add uditgoenka/ubench",
  },
  {
    name: "Plan the feature",
    text: "Say what you want in one sentence. The skill asks questions until the plan is clear, then writes and checks a numbered folder. It stops when plan problems reads 0.",
    code: "/ubench-plan add team invites with roles and an expiry date",
  },
  {
    name: "Build it",
    text: "Point the build skill at the folder. It locks a check, sees it fail, then builds thin slices until the score hits the target and every gate has a proof line.",
    code: "/ubench-build ubench-plan/01-team-invites",
  },
  {
    name: "Hunt the bugs",
    text: "Aim the bug hunter at a flow. Every suspect gets a row, every bug gets a reproduction, and no fix lands without a cause and a prevention rule.",
    code: "/ubench-bug-hunter the invite and accept flow",
  },
  {
    name: "Convert when the code fights back",
    text: "When a codebase is too tangled to change safely, the convert skill measures it, proposes a target shape and asks you before each phase.",
    code: "/ubench-convert this repo: untangle the modules and cut dead code",
  },
]

export default function Guide() {
  return (
    <>
      <JsonLd
        data={{
          "@context": "https://schema.org",
          "@type": "HowTo",
          name: title,
          description,
          url: SITE + "/guide",
          step: steps.map((s, i) => ({
            "@type": "HowToStep",
            position: i + 1,
            name: s.name,
            text: s.text,
          })),
        }}
      />
      <section className="wrap page-head">
        <p className="eyebrow">Guide</p>
        <h1>From idea to proven code in five steps</h1>
        <p className="lede">
          Each step ends on a number a script printed, not on the agent saying it is done.
        </p>
      </section>
      <Sponsor />
      <ol className="wrap guide-steps">
        {steps.map((s, i) => (
          <li key={s.name} className="guide-step">
            <span className="num">{i + 1}</span>
            <div>
              <h2>{s.name}</h2>
              <p className="muted">{s.text}</p>
              <Code code={s.code} />
            </div>
          </li>
        ))}
      </ol>
      <section className="wrap block">
        <h2>Tips</h2>
        <ul className="ticks">
          <li>
            Read the plan folder before you build. It is the contract the build is checked against.
          </li>
          <li>
            When the score keeper prints STUCK, the skill stops coding and thinks first. Let it.
          </li>
          <li>A false alarm in a scan gets a reason, not a deleted check.</li>
        </ul>
        <div className="actions">
          <Link href="/skills" className="btn primary">
            See every phase
          </Link>
          <Link href="/docs" className="btn">
            Read the docs
          </Link>
        </div>
      </section>
    </>
  )
}
