"use client"
import { useEffect, useState } from "react"
import { Code } from "../code"
import type { Part } from "./parts"
import type { Section } from "./sections"

const Out = ({ out }: { out: NonNullable<Section["out"]> }) => (
  <pre className="ex-out">
    <span className="t-dim">{"$ python3 " + out.cmd}</span>
    {out.lines.map((l) => (
      <span key={l.t} className={l.tone ? "t-" + l.tone : undefined}>
        {l.t}
      </span>
    ))}
  </pre>
)

export function Playbook({ parts, sections }: { parts: Part[]; sections: Section[] }) {
  const [active, setActive] = useState(parts[0].id)
  const [open, setOpen] = useState<string | null>(null)

  useEffect(() => {
    const pick = () => {
      const h = window.location.hash.slice(1)
      const part = parts.find((p) => p.id === h)
      const sec = sections.find((s) => s.id === h)
      if (part) setActive(part.id)
      if (sec) {
        setActive(parts.find((p) => p.group === sec.group)!.id)
        setOpen(sec.id)
      }
    }
    pick()
    window.addEventListener("hashchange", pick)
    return () => window.removeEventListener("hashchange", pick)
  }, [parts, sections])

  const go = (id: string) => {
    setActive(id)
    setOpen(null)
    history.replaceState(null, "", "#" + id)
  }

  return (
    <div className="wrap pb">
      <nav className="pb-nav" aria-label="Skills">
        {parts.map((p) => (
          <button
            key={p.id}
            type="button"
            data-part-link
            aria-current={p.id === active ? "true" : undefined}
            onClick={() => go(p.id)}
          >
            <span className="pb-tag">{p.tag}</span>
            {p.group}
          </button>
        ))}
      </nav>
      <div className="pb-main">
        {parts.map((p, i) => (
          <section key={p.id} id={p.id} data-part hidden={p.id !== active} className="pb-part">
            <nav className="pb-side" aria-label={p.group + " sections"}>
              <a href={"#" + p.id + "-prompt"}>Prompt</a>
              <a href={"#" + p.id + "-cases"}>Use cases</a>
              <a href={"#" + p.id + "-plays"}>From a real release</a>
              <a href={"#" + p.id + "-steps"}>Step by step</a>
            </nav>
            <div className="pb-content">
            <h2 className="pb-title">{p.line}</h2>
            <p className="pb-when">{p.when}</p>

            <div data-prompt id={p.id + "-prompt"}>
              <p className="pb-label">Copy this prompt</p>
              <Code code={p.prompt} />
            </div>

            <h3 className="pb-h3" id={p.id + "-cases"}>Use cases</h3>
            <div className="pb-cases">
              {p.cases.map((c) => (
                <article key={c.title} className="pb-case">
                  <div>
                    <h4>{c.title}</h4>
                    <p className="pb-story">{c.story}</p>
                  </div>
                  <Code code={c.prompt} />
                </article>
              ))}
            </div>

            <h3 className="pb-h3" id={p.id + "-plays"}>From a real release</h3>
            <div className="pb-cases">
              {p.plays.map((c) => (
                <article key={c.title} className="pb-case">
                  <div>
                    <h4>{c.title}</h4>
                    <p className="pb-story">{c.why}</p>
                  </div>
                  <Code code={c.prompt} />
                </article>
              ))}
            </div>

            <h3 className="pb-h3" id={p.id + "-steps"}>Step by step</h3>
            <div className="pb-steps">
              {sections
                .filter((s) => s.group === p.group)
                .map((s, n) => (
                  <details
                    key={s.id}
                    id={s.id}
                    className="pb-step"
                    open={open === s.id}
                    onToggle={(e) => (e.currentTarget.open ? setOpen(s.id) : open === s.id && setOpen(null))}
                  >
                    <summary>
                      <span className="pb-n">{String(n + 1).padStart(2, "0")}</span>
                      <span className="pb-st">{s.title}</span>
                    </summary>
                    <div className="pb-body">
                      <p>{s.lede}</p>
                      {s.steps ? (
                        <ol className="ex-steps">
                          {s.steps.map((t) => (
                            <li key={t}>{t}</li>
                          ))}
                        </ol>
                      ) : null}
                      {s.code ? <Code code={s.code} /> : null}
                      {s.out ? <Out out={s.out} /> : null}
                    </div>
                  </details>
                ))}
            </div>

            {parts[i + 1] ? (
              <button type="button" className="pb-next" onClick={() => go(parts[i + 1].id)}>
                Next: {parts[i + 1].group}
              </button>
            ) : null}
            </div>
          </section>
        ))}
      </div>
    </div>
  )
}
