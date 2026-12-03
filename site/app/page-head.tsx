import type { ReactNode } from "react"
import "./home.css"
import "./pages.css"
import { HeroTicket } from "./sponsor"

type Props = { n: string; title: string; lede: ReactNode; children?: ReactNode }

export const PageHead = ({ n, title, lede, children }: Props) => (
  <section className="wrap page-hero">
    <div className="page-hero-copy">
      <p className="sec-n">{n}</p>
      <h1>{title}</h1>
      <p className="lede">{lede}</p>
      {children}
    </div>
    <HeroTicket />
  </section>
)
