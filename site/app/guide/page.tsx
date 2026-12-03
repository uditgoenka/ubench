import { alternates } from "../page-data"
import type { Metadata } from "next"
import Link from "next/link"
import { Code } from "../code"
import { SITE, OG_IMAGES } from "../content"
import "../hero.css"
import { JsonLd } from "../json-ld"
import { PageHead } from "../page-head"
import { Sponsor } from "../sponsor"

const title = "ubench guide: one feature through all four skills"
const description =
  "A step-by-step walk from an idea to shipped, proven code with ubench: plan, build, hunt bugs and convert."

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: alternates("guide"),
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

type Step = (typeof steps)[number]

const TIPS = [
  "Read the plan folder before you build. It is the contract the build is checked against.",
  "When the score keeper prints STUCK, the skill stops coding and thinks first. Let it.",
  "A false alarm in a scan gets a reason, not a deleted check.",
]

const LD = {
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
}

const stepCard = (s: Step, i: number) => (
  <li key={s.name} className="guide-card" data-guide-step={i + 1}>
    <span className="guide-num">{String(i + 1).padStart(2, "0")}</span>
    <div>
      <h2>{s.name}</h2>
      <p>{s.text}</p>
      <Code code={s.code} />
    </div>
  </li>
)

export default function Guide() {
  return (
    <>
      <JsonLd data={LD} />
      <PageHead
        n="Guide"
        title="From idea to proven code in five steps"
        lede="Each step ends on a number a script printed, not on the agent saying it is done."
      />
      <Sponsor />
      <section className="wrap sec">
        <ol className="guide-list">{steps.map(stepCard)}</ol>
      </section>
      <section className="wrap sec page-next">
        <h2>Tips</h2>
        <ul className="points">
          {TIPS.map((t) => (
            <li key={t}>{t}</li>
          ))}
        </ul>
        <div className="hero-actions">
          <Link className="cta-btn" href="/skills">
            See every phase <span aria-hidden="true">→</span>
          </Link>
          <Link className="text-link" href="/docs">
            Read the docs
          </Link>
        </div>
      </section>
    </>
  )
}
