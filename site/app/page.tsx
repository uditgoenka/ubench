import type { Metadata } from "next"
import Link from "next/link"
import { Code } from "./code"
import { faq, OG_IMAGES, REPO, SITE, skills, SPONSOR } from "./content"
import { Faq } from "./faq"
import { InstallTabs } from "./install-tabs"
import { JsonLd } from "./json-ld"

export const metadata: Metadata = {
  title: { absolute: "ubench: agent skills that plan, build and hunt bugs with proof" },
  alternates: { canonical: "/" },
  openGraph: {
    title: "ubench: agent skills that plan, build and hunt bugs with proof",
    url: "/",
    images: OG_IMAGES,
  },
}

const climb = `Climb invites started on branch climb/invites. Baseline 2, bar 0 (min).
UNDONE step 1: 5 is not better than 2. worse idea
KEPT step 2: 0. send the invite email
DONE: best 0 reached the bar 0.`

const machine = `$ python3 machine.py check 05-state-machines.md
Invite: 1 moves, 2 problem(s)
  PROBLEM end state 'expired' is not in the table
  PROBLEM stored value 'expired' has no row in the table
machine problems: 2`

export default function Home() {
  return (
    <>
      <JsonLd
        data={[
          {
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            name: "ubench",
            url: SITE,
            applicationCategory: "DeveloperApplication",
            operatingSystem: "macOS, Linux, Windows",
            license: "https://www.apache.org/licenses/LICENSE-2.0",
            offers: { "@type": "Offer", price: "0", priceCurrency: "USD" },
            codeRepository: REPO,
            description:
              "Four agent skills for Claude Code and Codex that plan, build and hunt bugs, with a script that checks every claim.",
          },
          {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            mainEntity: faq.map(([q, a]) => ({
              "@type": "Question",
              name: q,
              acceptedAnswer: { "@type": "Answer", text: a },
            })),
          },
        ]}
      />
      <section className="hero">
        <div className="curves" aria-hidden="true">
          <img src="/curves.svg" alt="" width={1700} height={440} />
        </div>
        <div className="wrap">
          <p className="eyebrow">Agent skills for Claude Code and Codex</p>
          <h1>
            Plan it. Build it. Hunt the bugs.
            <br />
            <em>With proof at every step.</em>
          </h1>
          <p className="lede">
            Four skills that run a whole job from start to finish. A script owns every number, so
            the agent never grades its own work.
          </p>
          <div className="hero-install">
            <Code code="npx skills add uditgoenka/ubench" />
          </div>
          <div className="actions">
            <Link href="/guide" className="btn primary">
              Start the guide
            </Link>
            <a href={REPO} className="btn">
              Star on GitHub
            </a>
          </div>
        </div>
      </section>

      <section className="wrap sponsor" aria-label="Sponsor">
        <p className="eyebrow">Sponsored by</p>
        <a href={SPONSOR}>
          <img
            src="/60db-token-factory-banner.svg"
            alt="60dB Token Factory: unlimited tokens, one flat price, no token metering"
            width={830}
            height={180}
          />
        </a>
      </section>

      <section className="wrap block">
        <h2>How a run works</h2>
        <p className="muted">
          Pick the skill for the job. Each one ends only when its script says so.
        </p>
        <div className="grid4">
          {skills.map((s) => (
            <Link key={s.name} href={"/skills#" + s.name} className="card">
              <span className="verb">{s.verb}</span>
              <code>/{s.name}</code>
              <p>{s.line}</p>
            </Link>
          ))}
        </div>
      </section>

      <section className="wrap block split">
        <div>
          <h2>A plan with a hole does not pass</h2>
          <p className="muted">
            The plan skill writes one table for every stateful thing. machine.py reads the table and
            counts the holes. The plan is done when the count is zero.
          </p>
          <Code code="/ubench-plan add team invites with roles and an expiry date" />
        </div>
        <Code code={machine} copy={false} />
      </section>

      <section className="wrap block split">
        <div>
          <h2>The score keeper keeps wins and undoes losses</h2>
          <p className="muted">
            The build skill locks a check first and watches it fail. Then every idea is a step:
            better scores stay, worse ones are rolled back.
          </p>
          <Code code="/ubench-build ubench-plan/01-team-invites" />
        </div>
        <Code code={climb} copy={false} />
      </section>

      <section className="wrap block" id="install">
        <h2>Install</h2>
        <p className="muted">
          Pick one way. Do not mix a plugin with the script: the hooks would run twice.
        </p>
        <InstallTabs />
      </section>

      <section className="wrap block">
        <h2>Common questions</h2>
        <Faq />
      </section>

      <section className="wrap block cta">
        <h2>Try it on your next feature</h2>
        <p className="muted">Install, then give the plan skill one sentence about what you want.</p>
        <Code code="/ubench-plan add a weekly summary email for team admins" />
        <div className="actions">
          <Link href="/docs" className="btn">
            Read the docs
          </Link>
          <a href={SPONSOR} className="btn">
            Support the project
          </a>
        </div>
      </section>
    </>
  )
}
