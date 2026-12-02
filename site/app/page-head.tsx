import "./home.css"
import "./pages.css"

type Props = { n: string; title: string; lede: string }

export const PageHead = ({ n, title, lede }: Props) => (
  <section className="wrap sec">
    <header className="sec-head">
      <p className="sec-n">{n}</p>
      <h1>{title}</h1>
      <p className="lede">{lede}</p>
    </header>
  </section>
)
