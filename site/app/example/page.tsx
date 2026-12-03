import type { Metadata } from "next"
import { Code } from "../code"
import "../slop/slop.css"
import { GROUPS, INTRO, SECTIONS, type Section } from "./sections"
import "./example.css"

const title = "ubench playbook: get started with each skill, step by step"
const description =
  "A detailed guide to ubench, split by skill: get started, ubench-plan, ubench-build, ubench-bug-hunter and ubench-convert, with a worked example on shadcn-ui/taxonomy."

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: { canonical: "/example" },
  openGraph: { title, description, url: "/example" },
}

const Menu = () => (
  <nav className="slop-menu" aria-label="On this page">
    {GROUPS.map((g) => (
      <div key={g} className="ex-menu-group">
        <p>{g}</p>
        {SECTIONS.filter((s) => s.group === g).map((s) => (
          <a key={s.id} href={"#" + s.id}>
            {s.title}
          </a>
        ))}
      </div>
    ))}
  </nav>
)

const Out = ({ out }: { out: NonNullable<Section["out"]> }) => (
  <pre className="ex-out">
    <span className="t-dim">{"$ python3 $S/" + out.cmd}</span>
    {out.lines.map((l) => (
      <span key={l.t} className={l.tone ? "t-" + l.tone : undefined}>
        {l.t}
      </span>
    ))}
  </pre>
)

const Intro = ({ g }: { g: string }) => (
  <header className="ex-intro">
    <div className="ex-card">
      <span className="ex-card-tag">{INTRO[g].tag}</span>
      <span className="ex-card-name">{g}</span>
    </div>
    <div className="ex-intro-text">
      <h2>{INTRO[g].line}</h2>
      <p>{INTRO[g].when}</p>
    </div>
  </header>
)

const Sec = ({ s, n }: { s: Section; n: number }) => (
  <section className="slop-sec ex-sec" id={s.id}>
    <p className="ex-n">
      {String(n).padStart(2, "0")} · {s.group}
    </p>
    <h2>{s.title}</h2>
    <p className="lede">{s.lede}</p>
    {s.steps ? (
      <ol className="ex-steps">
        {s.steps.map((t) => (
          <li key={t}>{t}</li>
        ))}
      </ol>
    ) : null}
    {s.code ? <Code code={s.code} /> : null}
    {s.out ? <Out out={s.out} /> : null}
  </section>
)

export default function Example() {
  return (
    <>
      <section className="wrap sec slop-hero">
        <header className="sec-head">
          <p className="sec-n">Playbook</p>
          <h1>Get started with ubench, one skill at a time</h1>
          <p className="lede">
            {SECTIONS.length} sections in {GROUPS.length} parts: get started, then one part for each skill. Each part
            says when to use the skill, what it writes, the commands, and what done looks like.
          </p>
        </header>
      </section>
      <div className="wrap slop-body">
        <Menu />
        <div className="slop-main">
          {SECTIONS.map((s, i) => (
            <div key={s.id}>
              {i === 0 || SECTIONS[i - 1].group !== s.group ? <Intro g={s.group} /> : null}
              <Sec s={s} n={i + 1} />
            </div>
          ))}
        </div>
      </div>
    </>
  )
}
