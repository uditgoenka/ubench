import type { Metadata } from "next"
import { Code } from "../code"
import { installs, scripts, SITE, OG_IMAGES } from "../content"
import { JsonLd } from "../json-ld"
import { Sponsor } from "../sponsor"

const title = "ubench docs"
const description =
  "Install ubench, learn the nine proof scripts, the hooks, the run folders and the files each skill reads and writes."

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: { canonical: "/docs" },
  openGraph: { title, description, url: "/docs", images: OG_IMAGES },
}

const toc = [
  ["install", "Install"],
  ["update", "Update and remove"],
  ["scripts", "The nine scripts"],
  ["hooks", "Hooks"],
  ["files", "Files on disk"],
  ["ignore", "Silencing a false alarm"],
  ["layout", "Repo layout"],
]

export default function Docs() {
  return (
    <>
      <JsonLd
        data={{
          "@context": "https://schema.org",
          "@type": "TechArticle",
          headline: title,
          description,
          url: SITE + "/docs",
        }}
      />
      <div className="wrap docs">
        <aside className="toc" aria-label="On this page">
          {toc.map(([id, label]) => (
            <a key={id} href={"#" + id}>
              {label}
            </a>
          ))}
        </aside>
        <article className="prose">
          <p className="eyebrow">Docs</p>
          <h1>Reference</h1>
          <p className="lede">
            Everything ubench needs is Python 3 and git. The scripts use the standard library only.
          </p>
          <Sponsor inset />

          <h2 id="install">Install</h2>
          <p>Pick one way.</p>
          {installs.map((i) => (
            <div key={i.id}>
              <h3>{i.label}</h3>
              <Code code={i.code} />
              <p className="muted">{i.note}</p>
            </div>
          ))}
          <p>
            Other agents that read SKILL.md folders can load the skills too, for example with{" "}
            <code>npx skills add uditgoenka/ubench -a opencode</code>.
          </p>

          <h2 id="update">Update and remove</h2>
          <table>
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

          <h2 id="scripts">The nine scripts</h2>
          <p>
            Each skill ships its own copy. When a tool a skill names is missing, the skill installs
            it with the package manager your repo already uses.
          </p>
          <table>
            <tbody>
              {scripts.map(([name, job]) => (
                <tr key={name}>
                  <td>
                    <code>{name}</code>
                  </td>
                  <td>{job}</td>
                </tr>
              ))}
            </tbody>
          </table>

          <h2 id="hooks">Hooks</h2>
          <p>
            Two hooks come with the Claude Code plugin and the install script. One stops a turn from
            ending while gates are open. The other blocks edits to a locked check. Without them the
            skills still work.
          </p>

          <h2 id="files">Files on disk</h2>
          <ul>
            <li>
              <code>ubench-plan/NN-slug/</code>: one numbered folder per plan, with Tasks.md and
              GATES.md.
            </li>
            <li>
              <code>ubench-bug-hunter/NN-slug/bugs.csv</code>: one row per bug, with proof fields.
            </li>
            <li>
              <code>.ubench/active</code>: the ledgers the hooks guard. The hooks stay silent until
              a run lists one here.
            </li>
            <li>
              <code>~/.ubench/</code>: remembers your answer to the one-time star question.
            </li>
          </ul>

          <h2 id="ignore">Silencing a false alarm</h2>
          <p>
            The two screen scans must read 100. When one flags something that is fine, add a comment
            with <code>ubench-ignore: REASON</code> on that line. Every ignore is counted in the
            report.
          </p>

          <h2 id="layout">Repo layout</h2>
          <Code
            copy={false}
            code={`skills/<name>/SKILL.md        the phases
skills/<name>/references/     detail, loaded on demand
skills/<name>/scripts/        the nine scripts
shared/                       the one master copy of shared files
scripts/sync.py               copies shared/ into each skill
scripts/check.py              the repo's own check`}
          />
        </article>
      </div>
    </>
  )
}
