import { alternates } from "../page-data"
import type { Metadata } from "next"
import type { ReactNode } from "react"
import { Code } from "../code"
import { OG_IMAGES, SITE, scripts } from "../content"
import rules from "../data/rules.json"
import specimens from "../data/specimens.json"
import "../home.css"
import { JsonLd } from "../json-ld"
import { Sponsor } from "../sponsor"
import { Detector } from "./detector"
import "./slop.css"

type Rule = (typeof rules)[number]
type Specimen = (typeof specimens)[number]

const FAMILIES = [
  { id: "security", label: "Code security", about: "Holes and leaked keys in the code itself." },
  {
    id: "agent",
    label: "Agent setup",
    about: "Agent and tool-server settings that give too much away.",
  },
  {
    id: "config",
    label: "Config and CI",
    about: "Containers, workflows and server config left open.",
  },
  {
    id: "shape",
    label: "Code shape",
    about: "Code that runs and is still hard to read. N is a number the scanner fills in.",
  },
  { id: "look", label: "Screen look", about: "The marks of a generated screen." },
  {
    id: "a11y",
    label: "Accessibility",
    about: "Places where a keyboard or a screen reader gets stuck.",
  },
  { id: "react", label: "React", about: "React code that breaks state, speed or safety." },
].map((f) => ({ ...f, rules: rules.filter((r) => r.family === f.id) }))

type Family = (typeof FAMILIES)[number]

const GUARD_SCRIPTS = ["climb.py", "gates.py", "hook.py", "scan.py", "ui.py", "tracker.py"]
const GUARDS = scripts.filter(([name]) => GUARD_SCRIPTS.includes(name))

const RUNS = [
  { id: "shape", label: "Shape of the files you touched", code: "python3 $S/scan.py shape src" },
  {
    id: "security",
    label: "Security holes and leaked keys",
    code: "python3 $S/scan.py security .",
  },
  { id: "react", label: "React health, out of 100", code: "python3 $S/ui.py react ." },
  { id: "slop", label: "Generated look, out of 100", code: "python3 $S/ui.py slop ." },
]

const title = "Coding slop: " + rules.length + " kinds, and the scripts that catch each one"
const description =
  "What agent-written slop looks like in code, config and screens. " +
  rules.length +
  " rules in " +
  FAMILIES.length +
  " families, each read from the ubench scanner source, with measured examples."

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: alternates("slop"),
  openGraph: { title, description, url: "/slop", images: OG_IMAGES },
}

const LD = {
  "@context": "https://schema.org",
  "@type": "TechArticle",
  headline: title,
  description,
  url: SITE + "/slop",
}

const stat = (n: number, label: string) => (
  <li key={label}>
    <b>{n}</b>
    <span>{label}</span>
  </li>
)

const Top = () => (
  <section className="wrap sec slop-hero">
    <header className="sec-head">
      <p className="sec-n">Slop</p>
      <h1>What coding slop looks like, and the script that catches each kind</h1>
      <p className="lede">
        Agent-written code can run and still be wrong to keep: a ladder of branches, SQL built from
        a string, a click on a plain box. ubench has a rule for each kind. Every rule on this page
        is read from the scanner source.
      </p>
    </header>
    <ul className="slop-stats">
      {stat(rules.length, "rules")}
      {stat(FAMILIES.length, "families")}
      {stat(specimens.length, "measured examples")}
    </ul>
  </section>
)

const menuLink = (f: Family) => (
  <a key={f.id} href={"#" + f.id}>
    {f.label}
    <span data-menu-count={f.rules.length}>{f.rules.length}</span>
  </a>
)

const Menu = () => (
  <nav className="slop-menu" aria-label="On this page" data-slop-menu>
    <p>See it</p>
    <a href="#detector">Detector</a>
    <a href="#examples">Examples</a>
    <a href="#process">How ubench stops it</a>
    <a href="#run">Run it</a>
    <p>Rules</p>
    {FAMILIES.map(menuLink)}
  </nav>
)

type SecProps = {
  id: string
  head: ReactNode
  lede: string
  children: ReactNode
}

const Sec = ({ id, head, lede, children }: SecProps) => (
  <section className="slop-sec" id={id}>
    <h2>{head}</h2>
    <p className="lede">{lede}</p>
    {children}
  </section>
)

const chip = (id: string) => (
  <a key={id} className="slop-chip" href={"#rule-" + id}>
    {id}
  </a>
)

const fires = (n: number) => (n === 1 ? "rule fires" : "rules fire")

const example = (s: Specimen) => (
  <article key={s.id} className="slop-card" data-example={s.id}>
    <p className="slop-file">{s.file}</p>
    <h3>{s.label}</h3>
    <p className="slop-count">
      <b>{s.rules.length}</b> {fires(s.rules.length)}
    </p>
    <div className="slop-chips">{s.rules.map(chip)}</div>
    <p className="slop-after">After the fix: {s.fixedOut.at(-1)}</p>
  </article>
)

const guard = ([name, text]: [string, string]) => (
  <article key={name} className="slop-card" data-guard={name}>
    <h3>{name}</h3>
    <p>{text}</p>
  </article>
)

const run = (r: (typeof RUNS)[number]) => (
  <div key={r.id} className="slop-run-item" data-run={r.id}>
    <p>{r.label}</p>
    <Code code={r.code} />
  </div>
)

const level = (name: string) => (
  <span className="slop-level" data-level={name}>
    {name}
  </span>
)

const ruleCard = (r: Rule) => (
  <article key={r.id} className="slop-rule" id={"rule-" + r.id} data-rule={r.id}>
    <header>
      <code>{r.id}</code>
      {r.level && level(r.level)}
    </header>
    <p>{r.says}</p>
  </article>
)

const familyHead = (f: Family) => (
  <>
    {f.label} <span className="slop-n">{f.rules.length}</span>
  </>
)

const family = (f: Family) => (
  <Sec key={f.id} id={f.id} head={familyHead(f)} lede={f.about}>
    <div className="slop-rules">{f.rules.map(ruleCard)}</div>
  </Sec>
)

const LEDES = {
  detector:
    "Six small files with real slop in them. The output is the scanner's own, copied from a real run.",
  examples:
    "Each card names the rules that fired, and the last line the scanner printed after the fix.",
  process: "A rule only helps if the agent cannot skip it. Six scripts hold the line.",
  run: "Four commands. $S is the scripts folder of any ubench skill. Python 3 only.",
}

const Main = () => (
  <div className="slop-main">
    <Sec id="detector" head="Pick a kind. See what the scanner says." lede={LEDES.detector}>
      <Detector />
    </Sec>

    <Sec id="examples" head="Six files, before and after" lede={LEDES.examples}>
      <div className="slop-grid">{specimens.map(example)}</div>
    </Sec>

    <Sec id="process" head="How ubench stops slop from shipping" lede={LEDES.process}>
      <div className="slop-grid">{GUARDS.map(guard)}</div>
    </Sec>

    <Sec id="run" head="Run it on your repo" lede={LEDES.run}>
      <div className="slop-run">{RUNS.map(run)}</div>
    </Sec>

    {FAMILIES.map(family)}
  </div>
)

export default function SlopPage() {
  return (
    <>
      <JsonLd data={LD} />
      <Top />
      <Sponsor />
      <div className="wrap slop-body">
        <Menu />
        <Main />
      </div>
    </>
  )
}
