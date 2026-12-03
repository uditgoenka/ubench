import { AGENTS_DOC, alternates } from "../page-data"
import type { Metadata } from "next"
import type { ReactNode } from "react"
import { Code } from "../code"
import { installs, scripts, SITE, OG_IMAGES, type Install } from "../content"
import { JsonLd } from "../json-ld"
import { PageHead } from "../page-head"
import "../example/example.css"
import "../slop/slop.css"

const title = "ubench docs: install, proof scripts, hooks and run folders"
const description =
  "Install ubench, learn the nine proof scripts, the hooks, the run folders and the files each skill reads and writes."

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: alternates("docs"),
  openGraph: { title, description, url: "/docs", images: OG_IMAGES },
}

const LD = {
  "@context": "https://schema.org",
  "@type": "TechArticle",
  headline: title,
  description,
  url: SITE + "/docs",
}

const TOC = [
  ["install", "Install"],
  ["update", "Update and remove"],
  ["scripts", "The nine scripts"],
  ["hooks", "Hooks"],
  ["files", "Files on disk"],
  ["ignore", "Silencing a false alarm"],
  ["layout", "Repo layout"],
  ["agents", "For AI agents"],
]

const LAYOUT = `skills/<name>/SKILL.md        the phases
skills/<name>/references/     detail, loaded on demand
skills/<name>/scripts/        the nine scripts
shared/                       the one master copy of shared files
scripts/sync.py               copies shared/ into each skill
scripts/check.py              the repo's own check`

const Menu = () => (
  <nav className="pb-side" aria-label="On this page" data-doc-menu>
    {TOC.map(([id, label]) => (
      <a key={id} href={"#" + id}>
        {label}
      </a>
    ))}
  </nav>
)

const Sec = ({ id, head, children }: { id: string; head: string; children: ReactNode }) => (
  <section className="pb-sec" id={id}>
    <h3 className="pb-h3">{head}</h3>
    {children}
  </section>
)

const install = (i: Install) => (
  <article key={i.id} className="pb-case">
    <div>
      <h4>{i.label}</h4>
      <p className="pb-story">{i.note}</p>
    </div>
    <div data-prompt>
      <Code code={i.code} />
    </div>
  </article>
)

const script = ([name, job]: [string, string]) => (
  <article key={name} className="pb-case" data-script={name}>
    <h4>
      <code>{name}</code>
    </h4>
    <p className="pb-story">{job}</p>
  </article>
)

const FILES: [string, string][] = [
  ["ubench-plan/NN-slug/", "one numbered folder per plan, with Tasks.md and GATES.md."],
  ["ubench-bug-hunter/NN-slug/bugs.csv", "one row per bug, with proof fields."],
  [
    ".ubench/active",
    "the ledgers the hooks guard. The hooks stay silent until a run lists one here.",
  ],
  ["~/.ubench/", "remembers your answer to the one-time star question."],
]

const Main = () => (
  <div className="pb-content">
    <h2 className="pb-title">Install, run and look inside</h2>
    <p className="pb-when">Free. No account. No keys. Pick one install way, then read only the part you need.</p>
    <Sec id="install" head="Install">
      <div className="pb-cases">{installs.map(install)}</div>
      <p className="muted">
        Other agents that read SKILL.md folders can load the skills too, for example with{" "}
        <code>npx skills add uditgoenka/ubench -a opencode</code>.
      </p>
    </Sec>

    <Sec id="update" head="Update and remove">
      <div className="doc-scroll">
        <table className="doc-table">
          <thead>
            <tr>
              <th>Way</th>
              <th>Update</th>
              <th>Remove</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Claude Code plugin</td>
              <td>
                <code>claude plugin update ubench@ubench</code>
              </td>
              <td>
                <code>claude plugin uninstall ubench@ubench</code>
              </td>
            </tr>
            <tr>
              <td>Codex plugin</td>
              <td>
                <code>codex plugin marketplace upgrade</code>
              </td>
              <td>
                <code>codex plugin remove ubench@ubench</code>
              </td>
            </tr>
            <tr>
              <td>npx</td>
              <td>
                <code>npx skills update</code>
              </td>
              <td>
                <code>npx skills remove</code>
              </td>
            </tr>
            <tr>
              <td>Script</td>
              <td>
                <code>git pull &amp;&amp; ./install.sh</code>
              </td>
              <td>
                <code>./install.sh uninstall</code>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </Sec>

    <Sec id="scripts" head="The nine scripts">
      <p className="lede">
        Each skill ships its own copy. When a tool a skill names is missing, the skill installs it
        with the package manager your repo already uses.
      </p>
      <div className="pb-cases">{scripts.map(script)}</div>
    </Sec>

    <Sec id="hooks" head="Hooks">
      <p className="lede">
        Two hooks come with the Claude Code plugin and the install script. One stops a turn from
        ending while gates are open. The other blocks edits to a locked check. Without them the
        skills still work.
      </p>
    </Sec>

    <Sec id="files" head="Files on disk">
      <ul className="points">
        {FILES.map(([path, what]) => (
          <li key={path}>
            <code>{path}</code>: {what}
          </li>
        ))}
      </ul>
    </Sec>

    <Sec id="ignore" head="Silencing a false alarm">
      <p className="lede">
        The two screen scans must read 100. When one flags something that is fine, add a comment
        with <code>ubench-ignore: REASON</code> on that line. Every ignore is counted in the report.
      </p>
    </Sec>

    <Sec id="layout" head="Repo layout">
      <Code copy={false} code={LAYOUT} />
    </Sec>

    <Sec id="agents" head="For AI agents">
      <ul className="points">
        {AGENTS_DOC.map(([path, what]) => (
          <li key={path}>
            <code>{path}</code>: {what}
          </li>
        ))}
      </ul>
    </Sec>
  </div>
)

export default function Docs() {
  return (
    <>
      <JsonLd data={LD} />
      <PageHead
        n="Docs"
        title="Reference"
        lede="Everything ubench needs is Python 3 and git. The scripts use the standard library only."
      />
      <div className="wrap pb">
        <div className="pb-part">
          <Menu />
          <Main />
        </div>
      </div>
    </>
  )
}
