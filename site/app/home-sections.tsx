import Link from "next/link"
import type { ReactNode } from "react"
import { BenchStats } from "./bench-parts"
import { ChecksToggle } from "./checks-toggle"
import { Code } from "./code"
import { skills, type Skill } from "./content"
import bench from "./data/benchmark.json"
import home from "./data/home.json"
import "./home.css"
import { InstallTabs } from "./install-tabs"

type Line = { text: string; tone: string }
type Head = { title: string; lede: string }

const Lines = ({ lines }: { lines: Line[] }) => (
  <pre>
    {lines.map((l) => (
      <span key={l.text} className={"t-" + l.tone}>
        {l.text + "\n"}
      </span>
    ))}
  </pre>
)

const SecHead = ({ n, head }: { n: string; head: Head }) => (
  <header className="sec-head">
    <p className="sec-n">{n}</p>
    <h2>{head.title}</h2>
    <p className="lede">{head.lede}</p>
  </header>
)

type SecProps = {
  n: string
  head: Head
  mark: string
  children: ReactNode
  id?: string
}

const Sec = ({ n, head, mark, children, id }: SecProps) => (
  <section className="wrap sec" id={id} {...{ ["data-" + mark]: true }}>
    <SecHead n={n} head={head} />
    {children}
  </section>
)

const proofCard = (c: (typeof home.proof.cards)[number]) => (
  <li key={c.script} className="proof-card" data-proof-card>
    <div className="proof-who">
      <p className="proof-script">{c.script}</p>
      <p className="proof-says">{c.says}</p>
    </div>
    <Lines lines={c.lines} />
  </li>
)

export const ProofStrip = () => (
  <Sec mark="proof-strip" head={home.proof} n="01">
    <ul className="proof-grid">{home.proof.cards.map(proofCard)}</ul>
  </Sec>
)

type CatchItem = (typeof home.catches.items)[number]

const CatchStop = ({ c }: { c: CatchItem }) => (
  <div className="catch-stop">
    <p className="catch-on">
      <b>{c.script}</b> {c.stop}
    </p>
    <p className="catch-off">{home.catches.off}</p>
  </div>
)

const catchCard = (c: CatchItem) => (
  <li key={c.id} className="catch" data-catch={c.id}>
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d={c.icon} />
    </svg>
    <p className="catch-claim">{c.claim}</p>
    <CatchStop c={c} />
  </li>
)

export const Catches = () => (
  <Sec mark="catches" head={home.catches} n="02">
    <ChecksToggle>
      <ul className="catch-grid">{home.catches.items.map(catchCard)}</ul>
    </ChecksToggle>
  </Sec>
)

export const Phases = ({ list }: { list: string[] }) => (
  <ol className="phases">
    {list.map((p) => (
      <li key={p} data-phase={p}>
        {p}
      </li>
    ))}
  </ol>
)

const tryRow = (s: Skill) => (
  <li key={s.name} className="try-row">
    <div>
      <p className="try-verb">{s.verb}</p>
      <p className="try-line">{s.line}</p>
    </div>
    <div>
      <Code code={s.prompt} />
      <Phases list={s.phases} />
    </div>
  </li>
)

export const TryIt = () => (
  <Sec mark="try" head={home.tryIt} n="03">
    <ul className="try-list">{skills.map(tryRow)}</ul>
  </Sec>
)

const chartLabel = (l: (typeof home.action.labels)[number]) => (
  <text key={l.t} x={l.x} y={l.y}>
    {l.t}
  </text>
)

const Chart = () => (
  <svg
    className="chart"
    viewBox="0 0 420 210"
    role="img"
    aria-label="Score per step: 2, then 5 undone, then 0"
  >
    <path className="ch-axis" d="M40 20V170H400" />
    <path className="ch-target" d="M40 160H400" />
    <path className="ch-bad" d="M70 110L190 35" />
    <path className="ch-kept" d="M70 110H190L310 160" />
    <circle className="ch-dot" cx="70" cy="110" r="5" />
    <circle className="ch-dot-bad" cx="190" cy="35" r="5" />
    <circle className="ch-dot" cx="310" cy="160" r="5" />
    {home.action.labels.map(chartLabel)}
  </svg>
)

const Window = ({ children }: { children: ReactNode }) => (
  <div className="window">
    <p className="window-bar">climb/invites</p>
    {children}
  </div>
)

const ActionText = () => (
  <div>
    <SecHead n="04" head={home.action} />
    <ul className="points">
      {home.action.points.map((p) => (
        <li key={p}>{p}</li>
      ))}
    </ul>
  </div>
)

export const InAction = () => (
  <section className="wrap sec split-sec" data-in-action>
    <ActionText />
    <Window>
      <Chart />
      <Lines lines={home.action.lines} />
    </Window>
  </section>
)

const startCard = (c: (typeof home.start.cards)[number]) => (
  <Link key={c.skill} href={"/skills#" + c.skill} className="start-card" data-start-card>
    <span className="start-when">{c.when}</span>
    <code>/{c.skill}</code>
    <span className="start-then">{c.then}</span>
  </Link>
)

export const Start = () => (
  <Sec mark="start" head={home.start} n="05">
    <div className="start-grid">{home.start.cards.map(startCard)}</div>
  </Sec>
)

const whyRow = (r: (typeof home.why.rows)[number], i: number) => (
  <li key={r.title} className="why-row" data-why-row>
    <span className="why-n">{String(i + 1).padStart(2, "0")}</span>
    <h3>{r.title}</h3>
    <p>{r.text}</p>
  </li>
)

export const Why = () => (
  <Sec mark="why" head={home.why} n="06">
    <ol className="why-list">{home.why.rows.map(whyRow)}</ol>
  </Sec>
)

export const Benchmark = () => (
  <Sec mark="benchmark" head={bench} n="07">
    <BenchStats take={4} cols="four" />
    <p className="bench-more">
      <Link href="/benchmark" className="text-link">
        {bench.more}
      </Link>
    </p>
  </Sec>
)

type Step = { title: string; text: string; code?: string }

const StepBody = ({ s, i }: { s: Step; i: number }) => {
  if (i === 0) return <InstallTabs />
  return <Code code={s.code ?? ""} copy={i === 1} />
}

const installStep = (s: Step, i: number) => (
  <li key={s.title} className="step" data-install-step>
    <span className="step-n">{i + 1}</span>
    <div>
      <h3>{s.title}</h3>
      <p>{s.text}</p>
      <StepBody s={s} i={i} />
    </div>
  </li>
)

export const Install = () => (
  <Sec mark="install" head={home.install} id="install" n="08">
    <ol className="steps">{home.install.steps.map(installStep)}</ol>
  </Sec>
)
