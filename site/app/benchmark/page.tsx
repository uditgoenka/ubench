import { alternates } from "../page-data"
import type { Metadata } from "next"
import Link from "next/link"
import type { ReactNode } from "react"
import { BenchCuts, BenchTimeline } from "../bench-charts"
import { BenchChart, BenchStats } from "../bench-parts"
import { OG_IMAGES, SITE } from "../content"
import bench from "../data/benchmark.json"
import "../home.css"
import { JsonLd } from "../json-ld"
import { Sponsor } from "../sponsor"

const title = "ubench benchmark: 493 findings on one real rebuild"
const description =
  "Anonymous numbers from one production rebuild: 493 findings logged, 409 marked fixed, " +
  "298 with a score that reached 0. With the method and the limits."

export const metadata: Metadata = {
  title,
  description,
  alternates: alternates("benchmark"),
  openGraph: { title, description, url: "/benchmark", images: OG_IMAGES },
}

const LD = {
  "@context": "https://schema.org",
  "@type": "Dataset",
  name: title,
  description,
  url: SITE + "/benchmark",
  creator: { "@type": "Organization", name: "ubench" },
  license: "https://www.apache.org/licenses/LICENSE-2.0",
}

const line = (t: string) => <li key={t}>{t}</li>

const limit = (t: string) => (
  <li key={t} data-bench-limit>
    {t}
  </li>
)

const Top = () => (
  <section className="wrap sec bench-page">
    <header className="sec-head">
      <p className="sec-n">Benchmark</p>
      <h1>{bench.title}</h1>
      <p className="lede">{bench.lede}</p>
    </header>
  </section>
)

const Numbers = () => (
  <section className="wrap sec">
    <BenchStats take={bench.stats.length} cols="three" />
    <BenchChart />
  </section>
)

const chartSec = (part: { title: string; lede: string }, body: ReactNode) => (
  <section className="wrap sec">
    <header className="sec-head">
      <h2>{part.title}</h2>
      <p className="lede">{part.lede}</p>
    </header>
    {body}
  </section>
)

const Method = () => (
  <section className="wrap sec" data-bench-method>
    <header className="sec-head">
      <h2>{bench.method.title}</h2>
    </header>
    <ol className="bench-list">{bench.method.steps.map(line)}</ol>
  </section>
)

const Limits = () => (
  <section className="wrap sec">
    <header className="sec-head">
      <h2>{bench.limits.title}</h2>
    </header>
    <ul className="bench-list">{bench.limits.items.map(limit)}</ul>
    <p className="bench-more">
      <Link href="/#install" className="text-link">
        Install ubench
      </Link>
    </p>
  </section>
)

export default function Benchmark() {
  return (
    <>
      <JsonLd data={LD} />
      <Top />
      <Sponsor />
      <Numbers />
      {chartSec(bench.charts.time, <BenchTimeline />)}
      {chartSec(bench.charts.cuts, <BenchCuts />)}
      <Method />
      <Limits />
    </>
  )
}
