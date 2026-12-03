import { alternates } from "../page-data"
import type { Metadata } from "next"
import Link from "next/link"
import { Button } from "@ui-sdk/react/button"
import { Collapsible, CollapsiblePanel, CollapsibleTrigger } from "@ui-sdk/react/collapsible"
import { Code } from "../code"
import { SITE, OG_IMAGES } from "../content"
import "../example/example.css"
import { JsonLd } from "../json-ld"
import { PageHead } from "../page-head"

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
    id: "install",
    name: "Install once",
    story: "As a developer new to ubench, I want one command to install it, so that my agent can call the skills today.",
    text: "Pick one install way from the docs. The npx route is the quickest to try.",
    code: "npx skills add uditgoenka/ubench",
    get: ["The four skill folders in your agent's skills folder.", "No account, no keys. Python 3 and git are all it needs."],
  },
  {
    id: "plan",
    name: "Plan the feature",
    story: "As a developer with an idea, I want it turned into a checked plan, so that the build has a contract to meet.",
    text: "Say what you want in one sentence. The skill asks questions until the plan is clear, then writes and checks a numbered folder. It stops when plan problems reads 0.",
    code: "/ubench-plan add team invites with roles and an expiry date",
    get: ["A numbered folder under ubench-plan/ with Tasks.md and GATES.md.", "A check that prints plan problems: 0 before you build."],
  },
  {
    id: "build",
    name: "Build it",
    story: "As a developer with a plan, I want it built in small tested slices, so that done means a script said so.",
    text: "Point the build skill at the folder. It locks a check, sees it fail, then builds thin slices until the score hits the target and every gate has a proof line.",
    code: "/ubench-build ubench-plan/01-team-invites",
    get: ["A locked check that failed first, then reached its target.", "A proof line for every gate in GATES.md."],
  },
  {
    id: "hunt",
    name: "Hunt the bugs",
    story: "As a developer with working code, I want the hidden bugs found and proven, so that I fix real ones only.",
    text: "Aim the bug hunter at a flow. Every suspect gets a row, every bug gets a reproduction, and no fix lands without a cause and a prevention rule.",
    code: "/ubench-bug-hunter the invite and accept flow",
    get: ["bugs.csv with one row per suspect and its proof.", "A fix only after its reproduction fails, then passes."],
  },
  {
    id: "convert",
    name: "Convert when the code fights back",
    story: "As a developer in a tangled codebase, I want a measured plan to untangle it, so that each change stays safe.",
    text: "When a codebase is too tangled to change safely, the convert skill measures it, proposes a target shape and asks you before each phase.",
    code: "/ubench-convert this repo: untangle the modules and cut dead code",
    get: ["A before and after with a checked boundary table.", "Your yes before each phase starts."],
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

const stepRow = (s: Step, i: number) => (
  <article key={s.id} id={s.id} className="pb-case" data-guide-step={i + 1}>
    <div>
      <h3>
        <span className="pb-n">{String(i + 1).padStart(2, "0")}</span> {s.name}
      </h3>
      <p className="pb-story">{s.story}</p>
      <Collapsible className="pb-step">
        <CollapsibleTrigger className="pb-step-trigger">
          <span className="pb-st">What happens</span>
        </CollapsibleTrigger>
        <CollapsiblePanel className="pb-body" hiddenUntilFound>
          <p>{s.text}</p>
          <ul className="points">
            {s.get.map((g) => (
              <li key={g}>{g}</li>
            ))}
          </ul>
        </CollapsiblePanel>
      </Collapsible>
    </div>
    <div data-prompt>
      <Code code={s.code} />
    </div>
  </article>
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
      <div className="wrap pb">
        <div className="pb-part">
          <nav className="pb-side" aria-label="Steps">
            {steps.map((s) => (
              <a key={s.id} href={"#" + s.id}>
                {s.name}
              </a>
            ))}
            <a href="#tips">Tips</a>
          </nav>
          <div className="pb-content">
            <h2 className="pb-title">One feature, start to finish</h2>
            <p className="pb-when">Copy each prompt in order. Open a step only when you want the detail.</p>
            <div className="pb-cases">{steps.map(stepRow)}</div>
            <h3 className="pb-h3" id="tips">
              Tips
            </h3>
            <ul className="points">
              {TIPS.map((t) => (
                <li key={t}>{t}</li>
              ))}
            </ul>
            <div className="hero-actions">
              <Button className="cta-btn" render={<Link href="/skills" />}>
                See every phase <span aria-hidden="true">→</span>
              </Button>
              <Link className="text-link" href="/docs">
                Read the docs
              </Link>
            </div>
          </div>
        </div>
      </div>
    </>
  )
}
