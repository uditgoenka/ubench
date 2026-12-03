"use client"

import { useState } from "react"
import type { CSSProperties } from "react"
import { SegmentedControl, SegmentedControlIndicator, SegmentedControlItem } from "@ui-sdk/react/segmented-control"
import { Slider, SliderControl, SliderThumb, SliderTrack } from "@ui-sdk/react/slider"
import data from "./data/hero.json"

type Panel = (typeof data.panels)[number]
type PaneProps = { p: Panel }
type PillsProps = { skill: number; onSkill: (i: number) => void }
type RangeProps = { pos: number; onPos: (n: number) => void }

const RANGE_LABEL = "Move the line between the agent's claim and the script's proof"

const MARK_Y = [6, 52, 62, 74]

const Marks = ({ p }: PaneProps) => (
  <>
    {p.marks.map((text, i) => (
      <span
        key={p.id + text}
        className="cmp-mark"
        aria-hidden="true"
        style={{ "--y": MARK_Y[i] + "%", "--n": i } as CSSProperties}
      >
        <b>{text}</b>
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
  <Slider
    className="cmp-range"
    value={pos}
    min={0}
    max={100}
    onValueChange={(v) => onPos(Array.isArray(v) ? v[0] : v)}
  >
    <SliderControl className="cmp-range-control">
      <SliderTrack className="cmp-range-track">
        <SliderThumb className="cmp-range-thumb" aria-label={RANGE_LABEL} />
      </SliderTrack>
    </SliderControl>
  </Slider>
)

const Pills = ({ skill, onSkill }: PillsProps) => (
  <SegmentedControl
    className="cmp-pills"
    aria-label="Skill"
    value={String(skill)}
    onValueChange={(v) => v !== null && onSkill(Number(v))}
  >
    <SegmentedControlIndicator className="cmp-thumb" />
    {data.panels.map((p, i) => (
      <SegmentedControlItem key={p.id} value={String(i)} data-skill-pill>
        {p.label}
      </SegmentedControlItem>
    ))}
  </SegmentedControl>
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
        <Marks p={panel} />
        <span className="cmp-seam" aria-hidden="true" />
        <Range pos={pos} onPos={setPos} />
      </div>
      <Pills skill={skill} onSkill={setSkill} />
      <p className="cmp-hint">Drag the line, or pick a skill.</p>
    </div>
  )
}
