"use client"

import { Button } from "@ui-sdk/react/button"
import { Tabs, TabsList, TabsPanel, TabsTab } from "@ui-sdk/react/tabs"
import { useState } from "react"
import specimens from "../data/specimens.json"

type Specimen = (typeof specimens)[number]

const FOUND = /^(PROBLEM|high|medium|low)\b/
const CLEAN = /problems: 0|100\/100/

function tone(line: string) {
  if (FOUND.test(line)) return "t-bad"
  return CLEAN.test(line) ? "t-ok" : "t-dim"
}

const rows = (text: string) => text.split("\n").map((line, at) => ({ line, n: at + 1 }))

const Source = ({ text, flagged }: { text: string; flagged: number[] }) => (
  <pre className="slop-src">
    {rows(text).map((row) => (
      <span key={row.n} data-flag={flagged.includes(row.n) || undefined}>
        {row.line || " "}
      </span>
    ))}
  </pre>
)

const outLine = (line: string) => (
  <span key={line} className={tone(line)}>
    {line}
  </span>
)

const Output = ({ cmd, lines }: { cmd: string; lines: string[] }) => (
  <div className="window slop-out">
    <p className="window-bar">$ {cmd}</p>
    <pre>{lines.map(outLine)}</pre>
  </div>
)

function view(s: Specimen, fixed: boolean) {
  if (fixed) return { text: s.fixed, flagged: [] as number[], lines: s.fixedOut }
  return { text: s.bad, flagged: s.flagged, lines: s.out }
}

const Stage = ({ s, fixed }: { s: Specimen; fixed: boolean }) => {
  const v = view(s, fixed)
  return (
    <div className="slop-stage">
      <div>
        <p className="slop-file">{s.file}</p>
        <Source text={v.text} flagged={v.flagged} />
      </div>
      <Output cmd={s.cmd} lines={v.lines} />
    </div>
  )
}

const tab = (s: Specimen) => (
  <TabsTab key={s.id} value={s.id} className="slop-tab">
    {s.label}
  </TabsTab>
)

const Bar = ({ fixed, flip }: { fixed: boolean; flip: () => void }) => (
  <div className="slop-bar">
    <TabsList aria-label="Kind of slop" className="slop-tab-list">
      {specimens.map(tab)}
    </TabsList>
    <Button className="slop-switch" aria-pressed={fixed} onClick={flip}>
      {fixed ? "Show the slop" : "Show the fix"}
    </Button>
  </div>
)

const panel = (fixed: boolean) => (s: Specimen) => (
  <TabsPanel key={s.id} value={s.id} className="slop-panel">
    <Stage s={s} fixed={fixed} />
  </TabsPanel>
)

export function Detector() {
  const [fixed, setFixed] = useState(false)
  return (
    <div data-detector data-view={fixed ? "fixed" : "slop"}>
      <Tabs defaultValue={specimens[0].id} className="slop-tabs">
        <Bar fixed={fixed} flip={() => setFixed(!fixed)} />
        {specimens.map(panel(fixed))}
      </Tabs>
    </div>
  )
}
