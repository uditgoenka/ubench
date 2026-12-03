import type { Metadata } from "next"
import Link from "next/link"
import { Code } from "../code"
import ex from "../data/example.json"
import { PageHead } from "../page-head"

const title = "ubench example: four scripts on a real open-source repo"
const description =
  "Real output from the ubench scripts run on shadcn-ui/taxonomy. Every line was printed by a script, and you can run the same commands yourself."

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: { canonical: "/example" },
  openGraph: { title, description, url: "/example" },
}

type Run = (typeof ex.runs)[number]

const run = (r: Run) => (
  <li key={r.script} className="proof-card">
    <div className="proof-who">
      <p className="proof-script">{r.script}</p>
      <p className="proof-says">{r.says}</p>
    </div>
    <pre>
      {r.lines.map((l) => (
        <span key={l.text} className={"t-" + l.tone}>
          {l.text + "\n"}
        </span>
      ))}
    </pre>
  </li>
)

export default function Example() {
  return (
    <>
      <PageHead
        n="Example"
        title="Four scripts on a real repo"
        lede={"We ran the ubench scripts on " + ex.repo + " at commit " + ex.commit + " (" + ex.date + "). Nothing below was typed by hand."}
      />
      <section className="wrap sec">
        <ul className="proof-grid">{ex.runs.map(run)}</ul>
      </section>
      <section className="wrap sec split-sec">
        <div>
          <header className="sec-head">
            <h2>Where the state table came from</h2>
            <p className="lede">
              machine.py checks a table, not the code. This table was written by reading the code in
              app/api/webhooks/stripe/route.ts, which handles only checkout.session.completed and
              invoice.payment_succeeded.
            </p>
          </header>
          <ul className="points">
            <li>We added the end state cancelled. The code never uses it.</li>
            <li>So the 3 problems say: nothing in this repo ends or cancels a subscription.</li>
            <li>A failed payment is not handled either.</li>
          </ul>
        </div>
        <Code code={ex.table} />
      </section>
      <section className="wrap sec page-next">
        <h2>Run it yourself</h2>
        <Code code={"git clone https://github.com/" + ex.repo + "\ncd taxonomy && git checkout " + ex.commit + "\npython3 ~/.claude/skills/ubench-bug-hunter/scripts/ui.py react ."} />
        <div className="hero-actions">
          <Link className="cta-btn" href="/guide">
            Walk through all four skills <span aria-hidden="true">→</span>
          </Link>
        </div>
      </section>
    </>
  )
}
