"use client"

import { useState, type CSSProperties, type PointerEvent } from "react"
import { Collapsible, CollapsiblePanel, CollapsibleTrigger } from "@ui-sdk/react/collapsible"
import { SegmentedControl, SegmentedControlIndicator, SegmentedControlItem } from "@ui-sdk/react/segmented-control"
import { Slider, SliderControl, SliderIndicator, SliderThumb, SliderTrack } from "@ui-sdk/react/slider"
import bench from "./data/benchmark.json"

type Day = (typeof bench.days)[number]
type Row = {
  key: string
  label: string
  n: number
  of: number
}
type Scrubber = {
  at: number
  setAt: (i: number) => void
}
type Mode = "count" | "share"
type Mark = "proof" | "why" | "layer"

const DAYS = bench.days
const LAST = DAYS.length - 1
const STAMPS = DAYS.map((d) => d.t)
const SPAN = STAMPS[LAST] - STAMPS[0]
const JUMPS = STAMPS.slice(1).map((t, i) => t - STAMPS[i])
const GAP = JUMPS.indexOf(Math.max(...JUMPS))
const TOP = Math.ceil(DAYS[LAST].logged / 100) * 100

const x = (i: number) => ((STAMPS[i] - STAMPS[0]) / SPAN) * 100
const y = (n: number) => 100 - (n / TOP) * 100
const path = (pick: (d: Day) => number) => DAYS.map((d, i) => x(i) + "," + y(pick(d))).join(" ")
const logged = (d: Day) => d.logged
const fixed = (d: Day) => d.fixed

const nearest = (e: PointerEvent<HTMLDivElement>) => {
  const box = e.currentTarget.getBoundingClientRect()
  const at = ((e.clientX - box.left) / box.width) * 100
  const gaps = DAYS.map((_, i) => Math.abs(x(i) - at))

  return gaps.indexOf(Math.min(...gaps))
}

const Lines = () => (
  <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
    <rect className="bt-gap" x={x(GAP)} width={x(GAP + 1) - x(GAP)} height="100" />
    <polygon className="bt-area" points={path(fixed) + " 100,100 0,100"} />
    <polyline className="bt-line bt-logged" points={path(logged)} />
    <polyline className="bt-line bt-fixed" points={path(fixed)} />
  </svg>
)

const column = (on: number) => (d: Day, i: number) => (
  <span
    key={d.t}
    className="bt-day"
    data-bench-day={d.label}
    data-on={i === on}
    style={{ left: x(i) + "%" }}
  >
    <span className="bt-dot" style={{ top: y(d.logged) + "%" }} />
    <span className="bt-dot bt-dot-fixed" style={{ top: y(d.fixed) + "%" }} />
  </span>
)

const Readout = ({ d }: { d: Day }) => (
  <p className="bt-read" id="bt-read" aria-live="polite">
    <b>{d.label}</b>
    <span className="bt-k">{d.logged} logged</span>
    <span className="bt-k bt-k-fixed">{d.fixed} marked fixed</span>
    <span className="bt-rate">{share({ n: d.fixed, of: d.logged })} of logged</span>
  </p>
)

const tableRow = (d: Day) => (
  <tr key={d.t}>
    <th scope="row">{d.label}</th>
    <td>{d.logged}</td>
    <td>{d.fixed}</td>
  </tr>
)

const TABLE_HEAD = (
  <tr>
    <th scope="col">Day</th>
    <th scope="col">Logged</th>
    <th scope="col">Marked fixed</th>
  </tr>
)

const Table = () => (
  <Collapsible className="bt-table">
    <CollapsibleTrigger className="bt-table-trigger">{bench.charts.time.table}</CollapsibleTrigger>
    <CollapsiblePanel className="bt-table-panel" hiddenUntilFound>
      <table>
        <thead>{TABLE_HEAD}</thead>
        <tbody>{DAYS.map(tableRow)}</tbody>
      </table>
    </CollapsiblePanel>
  </Collapsible>
)

const GRID = [0, TOP / 2, TOP]
const TICKS = [0, GAP, GAP + 1, LAST]
const GAP_BOX = { left: x(GAP) + "%", width: x(GAP + 1) - x(GAP) + "%" }

const gridLine = (n: number) => (
  <span key={n} className="bt-grid" style={{ bottom: 100 - y(n) + "%" }}>
    {n}
  </span>
)

const tick = (i: number) => (
  <span key={DAYS[i].label} className="bt-tick" data-edge={EDGE[i]} style={{ left: x(i) + "%" }}>
    {DAYS[i].label}
  </span>
)

const EDGE: Record<number, string> = { 0: "start", [LAST]: "end" }

const Plot = ({ at, setAt }: Scrubber) => (
  <div
    className="bt-plot"
    onPointerMove={(e) => setAt(nearest(e))}
    onPointerDown={(e) => setAt(nearest(e))}
  >
    {GRID.map(gridLine)}
    <span className="bt-gap-note" style={GAP_BOX}>
      {bench.charts.time.gap}
    </span>
    <Lines />
    {DAYS.map(column(at))}
  </div>
)

const Scrub = ({ at, setAt }: Scrubber) => (
  <div className="bt-scrub">
    <span aria-hidden="true">{bench.charts.time.scrub}</span>
    <Slider
      className="bt-scrub-slider"
      data-bench-scrub
      value={at}
      min={0}
      max={LAST}
      step={1}
      onValueChange={(v) => setAt(Array.isArray(v) ? v[0] : v)}
    >
      <SliderControl className="bt-scrub-control">
        <SliderTrack className="bt-scrub-track">
          <SliderIndicator className="bt-scrub-fill" />
          <SliderThumb className="bt-scrub-thumb" aria-label={bench.charts.time.scrub} aria-describedby="bt-read" />
        </SliderTrack>
      </SliderControl>
    </Slider>
  </div>
)

const Axis = () => <p className="bt-axis">{TICKS.map(tick)}</p>

export function BenchTimeline() {
  const [at, setAt] = useState(LAST)

  return (
    <figure className="bench-chart bench-time" data-bench-chart>
      <Readout d={DAYS[at]} />
      <Plot at={at} setAt={setAt} />
      <Axis />
      <Scrub at={at} setAt={setAt} />
      <figcaption>{bench.charts.time.note}</figcaption>
      <Table />
    </figure>
  )
}

function share(r: { n: number; of: number }) {
  return Math.round((r.n / r.of) * 100) + "%"
}
const SHOW = { count: (r: Row) => r.n + " of " + r.of, share }
const OTHER: Record<Mode, Mode> = { count: "share", share: "count" }

const bar = (mark: Mark, mode: Mode, top: number) => (r: Row) => {
  const span = { count: r.of / top, share: 1 }[mode]
  const size = { "--span": span, "--fill": r.n / r.of } as CSSProperties

  return (
    <li key={r.key} className="bb-row" {...{ ["data-bench-" + mark]: r.key }}>
      <span className="bb-label">{r.label}</span>
      <span className="bb-track" style={size} />
      <span className="bb-n">
        {SHOW[mode](r)} <i>{SHOW[OTHER[mode]](r)}</i>
      </span>
    </li>
  )
}

const GROUPS: { mark: Mark; rows: Row[] }[] = [
  { mark: "proof", rows: bench.proof },
  { mark: "why", rows: bench.why },
  { mark: "layer", rows: bench.layers },
]

const group = (mode: Mode) => (g: (typeof GROUPS)[number]) => {
  const top = Math.max(...g.rows.map((r) => r.of))
  const head = bench.charts[g.mark]

  return (
    <figure key={g.mark} className="bench-chart bench-bars" data-bench-chart>
      <figcaption>
        <b>{head.title}</b>
        <span>{head.note}</span>
      </figcaption>
      <ul>{g.rows.map(bar(g.mark, mode, top))}</ul>
    </figure>
  )
}

const MODES: { key: Mode; label: string }[] = [
  { key: "count", label: "Count" },
  { key: "share", label: "Share" },
]

export function BenchCuts() {
  const [mode, setMode] = useState<Mode>("count")

  const pick = (m: (typeof MODES)[number]) => (
    <SegmentedControlItem key={m.key} value={m.key} data-bench-mode={m.key}>
      {m.label}
    </SegmentedControlItem>
  )

  return (
    <>
      <SegmentedControl
        className="bench-modes"
        aria-label="Show bars as"
        value={mode}
        onValueChange={(v) => v !== null && setMode(v as Mode)}
      >
        <SegmentedControlIndicator className="bench-modes-thumb" />
        {MODES.map(pick)}
      </SegmentedControl>
      <div className="bench-cols">{GROUPS.map(group(mode))}</div>
    </>
  )
}
