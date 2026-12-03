"use client"

import { useState } from "react"
import type { CSSProperties } from "react"
import data from "./data/hero.json"

type Panel = (typeof data.panels)[number]
type PaneProps = { p: Panel }
type PillsProps = { skill: number; onSkill: (i: number) => void }
type RangeProps = { pos: number; onPos: (n: number) => void }

const RANGE_LABEL = "Move the line between the agent's claim and the script's proof"

const MARKS = [
  { text: "Unchecked label", y: 6 },
  { text: "Claims done", y: 52 },
  { text: "No command run", y: 62 },
  { text: "No proof shown", y: 74 },
]

const Marks = () => (
  <>
    {MARKS.map((m, i) => (
      <span
        key={m.text}
        className="cmp-mark"
        aria-hidden="true"
        style={{ "--y": m.y + "%", "--n": i } as CSSProperties}
      >
        {m.text}
      </span>
    ))}
  </>
)

const Line = ({ text, tone }: Panel["out"][number]) => <span data-tone={tone}>{text + "\n"}</span>

const Before = ({ p }: PaneProps) => (
  <div className="cmp-pane cmp-before">
    <span className="cmp-label">Before: the agent says</span>
    <p className="cmp-claim">{p.claim}</p>
    <p className="cmp-note">No command run. No output shown.</p>
  </div>
)

const After = ({ p }: PaneProps) => (
  <div className="cmp-pane cmp-after">
    <span className="cmp-label">After: the script says</span>
    <pre className="cmp-term">
      {p.out.map((l) => (
        <Line key={l.text} {...l} />
      ))}
    </pre>
    <ul className="cmp-tags">
      {p.tags.map((t, i) => (
        <li key={t} style={{ "--n": i } as CSSProperties}>{t}</li>
      ))}
    </ul>
  </div>
)

const Range = ({ pos, onPos }: RangeProps) => (
  <input
    className="cmp-range"
    type="range"
    min={0}
    max={100}
    value={pos}
    aria-label={RANGE_LABEL}
    onChange={(e) => onPos(Number(e.target.value))}
  />
)

const Pills = ({ skill, onSkill }: PillsProps) => (
  <div className="cmp-pills" role="group" aria-label="Skill">
    <span className="cmp-thumb" aria-hidden="true" />
    {data.panels.map((p, i) => (
      <button
        key={p.id}
        type="button"
        data-skill-pill
        aria-pressed={i === skill}
        onClick={() => onSkill(i)}
      >
        {p.label}
      </button>
    ))}
  </div>
)

export function HeroCompare() {
  const [skill, setSkill] = useState(0)
  const [pos, setPos] = useState(46)
  const panel = data.panels[skill]
  const vars = { "--pos": pos + "%", "--p": pos, "--i": skill } as CSSProperties

  return (
    <div className="cmp" style={vars} data-compare>
      <div className="cmp-stage">
        <Before key={"b" + panel.id} p={panel} />
        <After key={"a" + panel.id} p={panel} />
        <span className="cmp-chip cmp-chip-before" aria-hidden="true">Before</span>
        <span className="cmp-chip cmp-chip-after" aria-hidden="true">After</span>
        <Marks />
        <span className="cmp-seam" aria-hidden="true" />
        <Range pos={pos} onPos={setPos} />
      </div>
      <Pills skill={skill} onSkill={setSkill} />
      <p className="cmp-hint">Drag the line, or pick a skill.</p>
    </div>
  )
}
