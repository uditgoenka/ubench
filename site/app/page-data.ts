import { scripts, SITE } from "./content"
import dates from "./data/dates.json"
import rules from "./data/rules.json"

export type PageKey = keyof typeof dates

export const SEARCH = SITE + "/.well-known/search?q={query}"
export const AGENT = {
  instructions:
    "Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.",
  endpoint: SEARCH,
  method: "GET",
  documentation: SITE + "/docs#agents",
}

export const FAMILIES = [
  { id: "security", label: "Code security", about: "Holes and leaked keys in the code itself." },
  { id: "agent", label: "Agent setup", about: "Agent and tool-server settings that give too much away." },
  { id: "config", label: "Config and CI", about: "Containers, workflows and server config left open." },
  {
    id: "shape",
    label: "Code shape",
    about: "Code that runs and is still hard to read. N is a number the scanner fills in.",
  },
  { id: "look", label: "Screen look", about: "The marks of a generated screen." },
  { id: "a11y", label: "Accessibility", about: "Places where a keyboard or a screen reader gets stuck." },
  { id: "react", label: "React", about: "React code that breaks state, speed or safety." },
].map((f) => ({ ...f, rules: rules.filter((r) => r.family === f.id) }))

const GUARD_SCRIPTS = ["climb.py", "gates.py", "hook.py", "scan.py", "ui.py", "tracker.py"]
export const GUARDS = scripts.filter(([name]) => GUARD_SCRIPTS.includes(name))

export const RUNS = [
  { id: "shape", label: "Shape of the files you touched", code: "python3 $S/scan.py shape src" },
  { id: "security", label: "Security holes and leaked keys", code: "python3 $S/scan.py security ." },
  { id: "react", label: "React health, out of 100", code: "python3 $S/ui.py react ." },
  { id: "slop", label: "Generated look, out of 100", code: "python3 $S/ui.py slop ." },
]

export const LEDES = {
  detector:
    "Six small files with real slop in them. The output is the scanner's own, copied from a real run.",
  examples: "Each card names the rules that fired, and the last line the scanner printed after the fix.",
  process: "A rule only helps if the agent cannot skip it. Six scripts hold the line.",
  run: "Four commands. $S is the scripts folder of any ubench skill. Python 3 only.",
}

export const STEPS = [
  {
    name: "Install once",
    text: "Pick one install way from the docs. The npx route is the quickest to try.",
    code: "npx skills add uditgoenka/ubench",
  },
  {
    name: "Plan the feature",
    text: "Say what you want in one sentence. The skill asks questions until the plan is clear, then writes and checks a numbered folder. It stops when plan problems reads 0.",
    code: "/ubench-plan add team invites with roles and an expiry date",
  },
  {
    name: "Build it",
    text: "Point the build skill at the folder. It locks a check, sees it fail, then builds thin slices until the score hits the target and every gate has a proof line.",
    code: "/ubench-build ubench-plan/01-team-invites",
  },
  {
    name: "Hunt the bugs",
    text: "Aim the bug hunter at a flow. Every suspect gets a row, every bug gets a reproduction, and no fix lands without a cause and a prevention rule.",
    code: "/ubench-bug-hunter the invite and accept flow",
  },
  {
    name: "Convert when the code fights back",
    text: "When a codebase is too tangled to change safely, the convert skill measures it, proposes a target shape and asks you before each phase.",
    code: "/ubench-convert this repo: untangle the modules and cut dead code",
  },
]

export const TIPS = [
  "Read the plan folder before you build. It is the contract the build is checked against.",
  "When the score keeper prints STUCK, the skill stops coding and thinks first. Let it.",
  "A false alarm in a scan gets a reason, not a deleted check.",
]

export const UPDATES: [string, string, string][] = [
  ["Claude Code plugin", "claude plugin update ubench@ubench", "claude plugin uninstall ubench@ubench"],
  ["Codex plugin", "codex plugin marketplace upgrade", "codex plugin remove ubench@ubench"],
  ["npx", "npx skills update", "npx skills remove"],
  ["Script", "git pull && ./install.sh", "./install.sh uninstall"],
]

export const FILES: [string, string][] = [
  ["ubench-plan/NN-slug/", "one numbered folder per plan, with Tasks.md and GATES.md."],
  ["ubench-bug-hunter/NN-slug/bugs.csv", "one row per bug, with proof fields."],
  [".ubench/active", "the ledgers the hooks guard. The hooks stay silent until a run lists one here."],
  ["~/.ubench/", "remembers your answer to the one-time star question."],
]

export const LAYOUT = `skills/<name>/SKILL.md        the phases
skills/<name>/references/     detail, loaded on demand
skills/<name>/scripts/        the nine scripts
shared/                       the one master copy of shared files
scripts/sync.py               copies shared/ into each skill
scripts/check.py              the repo's own check`

export const HOOKS =
  "Two hooks come with the Claude Code plugin and the install script. One stops a turn from ending while gates are open. The other blocks edits to a locked check. Without them the skills still work."
export const IGNORE =
  "The two screen scans must read 100. When one flags something that is fine, add a comment with ubench-ignore: REASON on that line. Every ignore is counted in the report."
export const SCRIPTS_LEDE =
  "Each skill ships its own copy. When a tool a skill names is missing, the skill installs it with the package manager your repo already uses."
export const AGENTS_DOC: [string, string][] = [
  ["/llms.txt", "a short map of the site for AI tools, with a link to each page as Markdown."],
  ["/llms-full.txt", "every page as Markdown in one file."],
  ["/index.md, /skills.md, /docs.md, /guide.md, /example.md, /slop.md, /benchmark.md", "each page as Markdown. Asking a page with Accept: text/markdown gives the same text."],
  ["/.well-known/search?q=", "search across the site. GET with q, or QUERY with a text or JSON body. Results come back as Markdown with a source link and a score."],
  ["/rss.xml and /sitemap.xml", "every page with the date it last changed."],
]

export const HEADS = {
  home: { lead: "Plan it. Build it. Hunt the bugs.", em: "With proof at every step." },
  skills: {
    title: "Four skills. A script decides when each is done",
    lede: "Use them alone or in a chain. Plan hands to build. Convert hands to plan, then build.",
    part: "What each skill does",
    when: "Phases in order, what it leaves on disk, and the prompt to start it.",
  },
  docs: {
    title: "Reference",
    lede: "Everything ubench needs is Python 3 and git. The scripts use the standard library only.",
    part: "Install, run and look inside",
    when: "Free. No account. No keys. Pick one install way, then read only the part you need.",
  },
  guide: {
    title: "From idea to proven code in five steps",
    lede: "Each step ends on a number a script printed, not on the agent saying it is done.",
    part: "One feature, start to finish",
    when: "Copy each prompt in order. Open a step only when you want the detail.",
  },
  slop: {
    title: "What slop looks like, and the rule that catches it",
    lede: "Agent code can run and still be wrong to keep. ubench has a rule for each kind, read from the scanner source.",
    detector: "Pick a kind. See what the scanner says.",
    examples: "Six files, before and after",
    process: "How ubench stops slop from shipping",
    run: "Run it on your repo",
  },
  example: {
    title: "Get started with ubench, one skill at a time",
    lede: "Pick a skill. Copy the prompt. Open a step only when you need it.",
  },
  cta: { title: "Try it on your next feature", lede: "Install, then give the plan skill one sentence about what you want." },
}

const slopTitle = "Coding slop: " + rules.length + " kinds, and the scripts that catch each one"

export const PAGES: Record<PageKey, { path: string; md: string; name: string; title: string; description: string }> = {
  home: {
    path: "/",
    md: "/index.md",
    name: "Home",
    title: "ubench: agent skills to plan, build and hunt bugs with proof",
    description:
      "Four open source skills for Claude Code and Codex. Plan it, build it, hunt the bugs, with a script that checks every claim.",
  },
  skills: {
    path: "/skills",
    md: "/skills.md",
    name: "Skills",
    title: "The four ubench skills",
    description:
      "What ubench-plan, ubench-build, ubench-bug-hunter and ubench-convert do, phase by phase, and what each one leaves on disk.",
  },
  docs: {
    path: "/docs",
    md: "/docs.md",
    name: "Docs",
    title: "ubench docs: install, proof scripts, hooks and run folders",
    description:
      "Install ubench, learn the nine proof scripts, the hooks, the run folders and the files each skill reads and writes.",
  },
  guide: {
    path: "/guide",
    md: "/guide.md",
    name: "Guide",
    title: "ubench guide: one feature through all four skills",
    description:
      "A step-by-step walk from an idea to shipped, proven code with ubench: plan, build, hunt bugs and convert.",
  },
  example: {
    path: "/example",
    md: "/example.md",
    name: "Playbook",
    title: "ubench playbook: get started with each skill, step by step",
    description:
      "A detailed guide to ubench, split by skill: get started, ubench-plan, ubench-build, ubench-bug-hunter and ubench-convert, with a worked example on shadcn-ui/taxonomy.",
  },
  slop: {
    path: "/slop",
    md: "/slop.md",
    name: "Slop",
    title: slopTitle,
    description:
      "What agent-written slop looks like in code, config and screens. " +
      rules.length +
      " rules in " +
      FAMILIES.length +
      " families, each read from the ubench scanner source, with measured examples.",
  },
  benchmark: {
    path: "/benchmark",
    md: "/benchmark.md",
    name: "Benchmark",
    title: "ubench benchmark: 493 findings on one real rebuild",
    description:
      "Anonymous numbers from one production rebuild: 493 findings logged, 409 marked fixed, 298 with a score that reached 0. With the method and the limits.",
  },
}

export const PAGE_KEYS = Object.keys(PAGES) as PageKey[]
export const UPDATED = dates

export const RSS_URL = SITE + "/rss.xml"
export const alternates = (key: PageKey) => ({
  canonical: PAGES[key].path,
  types: {
    "text/markdown": SITE + PAGES[key].md,
    "application/rss+xml": [{ url: RSS_URL, title: "ubench pages" }],
  },
})
