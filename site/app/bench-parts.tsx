import bench from "./data/benchmark.json"
import "./bench.css"

type Stat = (typeof bench.stats)[number]
type Part = (typeof bench.chart.parts)[number]

const stat = (s: Stat) => (
  <li key={s.label} className="bench-stat" data-bench-stat>
    <p className="bench-n">{s.n}</p>
    <p className="bench-label">{s.label}</p>
    <p className="bench-note">{s.note}</p>
  </li>
)

export const BenchStats = ({ take, cols }: { take: number; cols: string }) => (
  <ul className={"bench-grid bench-" + cols}>{bench.stats.slice(0, take).map(stat)}</ul>
)

const W = 1000
const width = (p: Part) => (p.n / bench.chart.total) * W
const start = (i: number) => bench.chart.parts.slice(0, i).reduce((x, p) => x + width(p), 0)

const bar = (p: Part, i: number) => (
  <rect key={p.key} className={"bb-" + p.key} x={start(i)} width={width(p)} height="36" />
)

const keyRow = (p: Part) => (
  <li key={p.key} className={"bk-" + p.key}>
    <b>{p.n}</b> {p.label}
  </li>
)

export const BenchChart = () => (
  <figure className="bench-chart" data-bench-chart>
    <svg
      viewBox="0 0 1000 36"
      preserveAspectRatio="none"
      role="img"
      aria-label="493 findings by outcome"
    >
      {bench.chart.parts.map(bar)}
    </svg>
    <ul className="bench-key">{bench.chart.parts.map(keyRow)}</ul>
  </figure>
)
