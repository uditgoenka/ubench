import { alternates } from "./page-data"
import type { Metadata } from "next"
import Link from "next/link"
import { Code } from "./code"
import { faq, OG_IMAGES, REPO, SITE, SPONSOR } from "./content"
import { Faq } from "./faq"
import { Hero } from "./hero"
import { Benchmark, Catches, InAction, Install } from "./home-sections"
import { ProofStrip, Start, TryIt, Why } from "./home-sections"
import { JsonLd } from "./json-ld"
import { Sponsor } from "./sponsor"

export const metadata: Metadata = {
  title: { absolute: "ubench: agent skills to plan, build and hunt bugs with proof" },
  alternates: alternates("home"),
  openGraph: {
    title: "ubench: agent skills to plan, build and hunt bugs with proof",
    url: "/",
    images: OG_IMAGES,
  },
}

const APP_LD = {
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  name: "ubench",
  url: SITE,
  applicationCategory: "DeveloperApplication",
  operatingSystem: "macOS, Linux, Windows",
  license: "https://www.apache.org/licenses/LICENSE-2.0",
  offers: { "@type": "Offer", price: "0", priceCurrency: "USD" },
  codeRepository: REPO,
  sameAs: [REPO],
  keywords: "agent skills, Claude Code, Codex, planning, bug hunting, test-first, proof scripts",
  description:
    "Four agent skills for Claude Code and Codex that plan, build and hunt bugs, " +
    "with a script that checks every claim.",
}

const question = ([q, a]: (typeof faq)[number]) => ({
  "@type": "Question",
  name: q,
  acceptedAnswer: { "@type": "Answer", text: a },
})

const FAQ_LD = {
  "@context": "https://schema.org",
  "@type": "FAQPage",
  mainEntity: faq.map(question),
}

const CtaLinks = () => (
  <div className="actions">
    <Link href="/docs" className="btn">
      Read the docs
    </Link>
    <a href={SPONSOR} className="btn">
      Support the project
    </a>
  </div>
)

export default function Home() {
  return (
    <>
      <JsonLd data={[APP_LD, FAQ_LD]} />
      <Hero />
      <Sponsor />
      <ProofStrip />
      <Catches />
      <TryIt />
      <InAction />
      <Start />
      <Why />
      <Benchmark />
      <Install />

      <section className="wrap block">
        <h2>Common questions</h2>
        <Faq />
      </section>

      <section className="wrap block cta">
        <h2>Try it on your next feature</h2>
        <p className="muted">Install, then give the plan skill one sentence about what you want.</p>
        <Code code="/ubench-plan add a weekly summary email for team admins" />
        <CtaLinks />
      </section>
    </>
  )
}
