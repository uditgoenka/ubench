"use client"
import { useEffect, useState } from "react"
import { Button } from "@ui-sdk/react/button"
import { Collapsible, CollapsiblePanel, CollapsibleTrigger } from "@ui-sdk/react/collapsible"
import { Tabs, TabsIndicator, TabsList, TabsPanel, TabsTab } from "@ui-sdk/react/tabs"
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
    <Tabs className="wrap pb" value={active} onValueChange={(v) => go(String(v))}>
      <TabsList className="pb-nav" aria-label="Skills">
        <TabsIndicator className="pb-nav-thumb" />
        {parts.map((p) => (
          <TabsTab key={p.id} value={p.id} data-part-link>
            <span className="pb-tag">{p.tag}</span>
            {p.group}
          </TabsTab>
        ))}
      </TabsList>
      <div className="pb-main">
        {parts.map((p, i) => (
          <TabsPanel key={p.id} value={p.id} keepMounted id={p.id} data-part className="pb-part">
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
                  <Collapsible
                    key={s.id}
                    id={s.id}
                    className="pb-step"
                    open={open === s.id}
                    onOpenChange={(o) => (o ? setOpen(s.id) : open === s.id && setOpen(null))}
                  >
                    <CollapsibleTrigger className="pb-step-trigger">
                      <span className="pb-n">{String(n + 1).padStart(2, "0")}</span>
                      <span className="pb-st">{s.title}</span>
                    </CollapsibleTrigger>
                    <CollapsiblePanel className="pb-body" hiddenUntilFound>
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
                    </CollapsiblePanel>
                  </Collapsible>
                ))}
            </div>

            {parts[i + 1] ? (
              <Button className="pb-next" onClick={() => go(parts[i + 1].id)}>
                Next: {parts[i + 1].group}
              </Button>
            ) : null}
            </div>
          </TabsPanel>
        ))}
      </div>
    </Tabs>
  )
}
