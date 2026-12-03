import { faq, installs, scripts, skills, SITE } from "../content"
import bench from "../data/benchmark.json"
import home from "../data/home.json"
import specimens from "../data/specimens.json"
import { PARTS } from "../example/parts"
import { SECTIONS } from "../example/sections"
import {
  AGENT, AGENTS_DOC, FAMILIES, FILES, GUARDS, HEADS, HOOKS, IGNORE, LAYOUT, LEDES, PAGES, PAGE_KEYS,
  RUNS, SCRIPTS_LEDE, STEPS, TIPS, UPDATED, UPDATES, type PageKey,
} from "../page-data"

const q = (s: string) => JSON.stringify(s)
const code = (s: string, lang = "") => "```" + lang + "\n" + s + "\n```"
const list = (items: string[]) => items.map((i) => "- " + i).join("\n")
const cell = (s: string | number) => String(s).replace(/\|/g, "\\|").replace(/\n/g, " ")
const table = (head: string[], rows: (string | number)[][]) =>
  ["| " + head.join(" | ") + " |", "|" + head.map(() => " --- |").join(""), ...rows.map((r) => "| " + r.map(cell).join(" | ") + " |")].join("\n")

export const pageUrl = (k: PageKey) => SITE + (PAGES[k].path === "/" ? "" : PAGES[k].path)

const front = (k: PageKey) =>
  [
    "---",
    "title: " + q(PAGES[k].title),
    "description: " + q(PAGES[k].description),
    "url: " + pageUrl(k),
    "updated: " + UPDATED[k],
    "agent:",
    "  instructions: " + q(AGENT.instructions),
    "  endpoint: " + q(AGENT.endpoint),
    "  method: " + q(AGENT.method),
    "  documentation: " + q(AGENT.documentation),
    "---",
  ].join("\n")

const homeBody = () => [
  "# " + HEADS.home.lead + " " + HEADS.home.em, PAGES.home.description,
  "## " + home.proof.title, home.proof.lede,
  ...home.proof.cards.map((c) => "- **" + c.script + "** (" + c.says + "): " + c.lines.map((l) => "`" + l.text + "`").join(", ")),
  "## " + home.catches.title,
  ...home.catches.items.map((c) => "- Agent says: " + q(c.claim) + " " + c.script + ": " + c.stop),
  "## " + home.tryIt.title, home.tryIt.lede,
  ...skills.map((s) => "- **" + s.name + "**: " + s.line),
  "## " + home.action.title, home.action.lede, list(home.action.points),
  "## " + home.start.title,
  ...home.start.cards.map((c) => "- **" + c.skill + "**: " + c.when + ". " + c.then),
  "## " + home.why.title,
  ...home.why.rows.map((r) => "- **" + r.title + "**: " + r.text),
  "## " + bench.title, bench.lede,
  table(["Number", "What"], bench.stats.slice(0, 4).map((s) => [s.n, s.label])),
  "## " + home.install.title, home.install.lede,
  ...installs.map((i) => "### " + i.label + "\n\n" + code(i.code) + "\n\n" + i.note),
  "## Common questions",
  ...faq.map(([qq, a]) => "### " + qq + "\n\n" + a),
  "## " + HEADS.cta.title, HEADS.cta.lede,
]

const skillsBody = () => [
  "# " + HEADS.skills.title, HEADS.skills.lede,
  "## " + HEADS.skills.part, HEADS.skills.when,
  ...skills.map((s) => ["## " + s.name, s.line, "Phases: " + s.phases.join(", ") + ".", "What it leaves:", list(s.leaves), "Try it:", code(s.prompt)].join("\n\n")),
]

const docsBody = () => [
  "# " + HEADS.docs.title, HEADS.docs.lede,
  "## " + HEADS.docs.part, HEADS.docs.when,
  "## Install", "Free. No account. No keys. Pick one way.", ...installs.map((i) => "### " + i.label + "\n\n" + code(i.code) + "\n\n" + i.note),
  "## Update and remove", table(["Way", "Update", "Remove"], UPDATES.map(([w, u, r]) => [w, "`" + u + "`", "`" + r + "`"])),
  "## The nine scripts", SCRIPTS_LEDE, list(scripts.map(([n, t]) => "`" + n + "`: " + t)),
  "## Hooks", HOOKS,
  "## Files on disk", list(FILES.map(([p, w]) => "`" + p + "`: " + w)),
  "## Silencing a false alarm", IGNORE.replace("ubench-ignore: REASON", "`ubench-ignore: REASON`"),
  "## Repo layout", code(LAYOUT),
  "## For AI agents", list(AGENTS_DOC.map(([p, w]) => "`" + p + "`: " + w)),
]

const guideBody = () => [
  "# " + HEADS.guide.title, HEADS.guide.lede,
  "## " + HEADS.guide.part, HEADS.guide.when,
  ...STEPS.map((s, i) => "## " + (i + 1) + ". " + s.name + "\n\n" + s.text + "\n\n" + code(s.code)),
  "## Tips", list(TIPS),
]

const slopBody = () => [
  "# " + HEADS.slop.title, HEADS.slop.lede,
  "## " + HEADS.slop.detector, LEDES.detector,
  ...FAMILIES.map((f) => "## " + f.label + " " + f.rules.length + " rules\n\n" + f.about + "\n\n" + table(["Rule", "Level", "What it says"], f.rules.map((r) => ["`" + r.id + "`", r.level, r.says]))),
  "## " + HEADS.slop.examples, LEDES.examples,
  ...specimens.map((s) => "### " + s.label + " (" + s.file + ")\n\n" + code(s.cmd, "sh")),
  "## " + HEADS.slop.process, LEDES.process, list(GUARDS.map(([n, t]) => "`" + n + "`: " + t)),
  "## " + HEADS.slop.run, LEDES.run, ...RUNS.map((r) => "### " + r.label + "\n\n" + code(r.code, "sh")),
]

const benchBody = () => [
  "# " + bench.title, bench.lede,
  "## Numbers", table(["Number", "What", "Note"], bench.stats.map((s) => [s.n, s.label, s.note])),
  "## " + bench.charts.time.title, table(["Day", "Label", "Logged", "Fixed"], bench.days.map((d) => [d.t, d.label, d.logged, d.fixed])),
  "## " + bench.charts.cuts.title, bench.charts.cuts.lede,
  "### " + bench.charts.proof.title, table(["What", "Count", "Of"], bench.proof.map((r) => [r.label, r.n, r.of])),
  "### " + bench.charts.why.title, table(["Why", "Count", "Of"], bench.why.map((r) => [r.label, r.n, r.of])),
  "## " + bench.charts.layer.title, table(["Layer", "Count", "Of"], bench.layers.map((l) => [l.label, l.n, l.of])),
  "## " + bench.method.title, list(bench.method.steps.map(String)),
  "## " + bench.limits.title, list(bench.limits.items.map(String)),
]

const outBlock = (o: { cmd: string; lines: { t: string }[] }) => code(["$ " + o.cmd, ...o.lines.map((l) => l.t)].join("\n"))

const exampleBody = () => [
  "# " + HEADS.example.title, HEADS.example.lede,
  ...PARTS.map((p) =>
    [
      "## " + p.line, p.when, "Copy this prompt:", code(p.prompt),
      "### Use cases", ...p.cases.map((c) => "#### " + c.title + "\n\n" + c.story + "\n\n" + code(c.prompt)),
      "### From a real release", ...p.plays.map((c) => "#### " + c.title + "\n\n" + c.why + "\n\n" + code(c.prompt)),
      "### Step by step",
      ...SECTIONS.filter((s) => s.group === p.group).map((s, n) =>
        ["#### " + (n + 1) + ". " + s.title, s.lede, s.steps ? s.steps.map((t, i) => i + 1 + ". " + t).join("\n") : "", s.code ? code(s.code) : "", s.out ? outBlock(s.out) : ""]
          .filter(Boolean)
          .join("\n\n"),
      ),
    ].join("\n\n"),
  ),
]

const BODIES: Record<PageKey, () => string[]> = {
  home: homeBody, skills: skillsBody, docs: docsBody, guide: guideBody, example: exampleBody, slop: slopBody, benchmark: benchBody,
}

export const body = (k: PageKey) => BODIES[k]().join("\n\n") + "\n"
export const markdown = (k: PageKey) => front(k) + "\n\n" + body(k)
export const keyFor = (name: string): PageKey | undefined =>
  name === "index" ? "home" : PAGE_KEYS.find((k) => k === name && k !== "home")

export const mdResponse = (k: PageKey) =>
  new Response(markdown(k), {
    headers: {
      "Content-Type": "text/markdown; charset=utf-8",
      Vary: "Accept",
      Link: "<" + pageUrl(k) + '>; rel="canonical"',
      "Cache-Control": "public, max-age=0, must-revalidate",
    },
  })
