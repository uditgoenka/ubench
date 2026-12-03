import Link from "next/link"
import { REPO, SPONSOR } from "./content"
import { AgentLinks } from "./agent-links"
import { Brand } from "./logo"
import { ThemeSwitch } from "./theme-switch"

const Col = ({ title, children }: { title: string; children: React.ReactNode }) => (
  <div>
    <h2>{title}</h2>
    {children}
  </div>
)

export const Footer = () => (
  <footer className="foot">
    <div className="wrap foot-cols">
      <div>
        <Brand />
        <p className="muted">Plan it. Build it. Hunt the bugs. With proof at every step.</p>
        <ThemeSwitch />
      </div>

      <Col title="Site">
        <Link href="/skills">Skills</Link>
        <Link href="/docs">Docs</Link>
        <Link href="/guide">Guide</Link>
        <Link href="/slop">Slop</Link>
        <Link href="/benchmark">Benchmark</Link>
      </Col>

      <Col title="Project">
        <a href={REPO}>GitHub</a>
        <a href={REPO + "/blob/main/LICENSE"}>Apache 2.0 license</a>
        <a href={SPONSOR}>Sponsor: 60dB</a>
      </Col>
    </div>
    <div className="wrap foot-bottom">
      <AgentLinks />
    </div>
  </footer>
)
