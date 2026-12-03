import Link from "next/link"
import { HEADS } from "./page-data"
import { Button } from "@ui-sdk/react/button"
import { Code } from "./code"
import agents from "./data/agent-icons.json"
import "./hero.css"
import { HeroCompare } from "./hero-compare"
import { HeroTicket } from "./sponsor"

type Agent = (typeof agents)[number]

const LEDE =
  "Four skills that run a whole job from start to finish. " +
  "A script owns every number, so the agent never grades its own work."

const AgentIcon = ({ a }: { a: Agent }) => (
  <li data-agent={a.id} data-name={a.name} data-tested={a.tested}>
    <svg viewBox="0 0 24 24" role="img" aria-label={a.name}>
      <path d={a.path} />
    </svg>
  </li>
)

const AgentRow = () => (
  <div className="agents">
    <p className="agents-label">Works with</p>
    <ul>
      {agents.map((a) => (
        <AgentIcon key={a.id} a={a} />
      ))}
    </ul>
    <p className="agents-note">
      Tested end to end in Claude Code and Codex. The others install with{" "}
      <code>npx skills add</code>.
    </p>
  </div>
)

const HeroText = () => (
  <div className="hero-text">
    <h1>
      {HEADS.home.lead} <em>{HEADS.home.em}</em>
    </h1>
    <p className="lede">{LEDE}</p>
    <div className="hero-actions">
      <Button className="cta-btn" render={<Link href="/#install" />}>
        Install ubench <span aria-hidden="true">→</span>
      </Button>
      <Link className="text-link" href="/guide">
        How it works
      </Link>
    </div>
    <Code code="npx skills add uditgoenka/ubench" />
    <HeroTicket />
    <AgentRow />
  </div>
)

export const Hero = () => (
  <section className="hero" data-hero>
    <div className="curves" aria-hidden="true">
      <img src="/curves.svg" alt="" width={1700} height={440} />
    </div>
    <div className="wrap hero-grid">
      <HeroCompare />
      <HeroText />
    </div>
  </section>
)
