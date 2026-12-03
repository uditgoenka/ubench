export type Line = { t: string; tone?: "bad" | "ok" | "dim" }
export type Section = {
  id: string
  group: string
  title: string
  lede: string
  steps?: string[]
  code?: string
  out?: { cmd: string; lines: Line[] }
}

const b = (t: string): Line => ({ t, tone: "bad" })
const d = (t: string): Line => ({ t, tone: "dim" })
const k = (t: string): Line => ({ t, tone: "ok" })
const p = (t: string): Line => ({ t })

export const GROUPS = ["Get started", "ubench-plan", "ubench-build", "ubench-bug-hunter", "ubench-convert"]

const SECTIONS_RAW: Section[] = [
  {
    id: "what",
    group: "Start",
    title: "What ubench does",
    lede: "ubench is four skills for coding agents: plan, build, hunt bugs and convert. Each one ends in a line a script printed, not a claim the agent wrote.",
    steps: [
      "ubench-plan turns an idea into a checked plan folder.",
      "ubench-build builds that plan test-first until a locked score reaches 0.",
      "ubench-bug-hunter finds bugs, proves each one, then fixes it.",
      "ubench-convert measures a whole codebase and moves it to a sound structure.",
    ],
  },
  {
    id: "install",
    group: "Start",
    title: "Install",
    lede: "One clone and one script. It copies the four skills into your agent's skills folder. Python 3 is the only need.",
    code: "git clone https://github.com/uditgoenka/ubench\ncd ubench && ./install.sh",
  },
  {
    id: "call",
    group: "Start",
    title: "Call a skill",
    lede: "Type the skill name in your agent, then say what you want in plain words.",
    code: "/ubench-plan add team invites to the billing page\n/ubench-build ubench-plan/01-team-invites\n/ubench-bug-hunter the checkout flow\n/ubench-convert src/",
  },
  {
    id: "scripts",
    group: "Start",
    title: "The scripts folder",
    lede: "Every skill ships its own scripts folder. The docs call it $S. You can run any script yourself, outside the agent.",
    code: "S=~/.claude/skills/ubench-bug-hunter/scripts\npython3 $S/scan.py security .\npython3 $S/ui.py react .",
  },
  {
    id: "proof",
    group: "Start",
    title: "How proof works",
    lede: "climb.py holds a check the agent cannot edit. It runs the check after every change, keeps a change that lowers the score and undoes one that raises it.",
    steps: [
      "init: write a check that fails today, then lock it.",
      "try: make one change. The script keeps it or undoes it.",
      "relock: the only way to change a locked check, and it needs a reason.",
      "status: prints PROVEN only when the score reaches the target.",
    ],
    code: 'python3 $S/climb.py init invites --check "pytest tests/invites" --score "failed: (\\d+)" --target 0 --lock tests/invites\npython3 $S/climb.py try invites "send the invite email"\npython3 $S/climb.py status invites',
  },
  {
    id: "folders",
    group: "Start",
    title: "Run folders",
    lede: "Each run writes to a numbered folder in your repo, such as ubench-plan/01-team-invites/. A new session reads it and carries on.",
    steps: [
      "Tasks.md: one row per step. Only tracker.py changes a status.",
      "GATES.md: the commands that must pass before the work is done.",
      "bugs.csv: every suspect bug, with how it was reproduced.",
    ],
  },
  {
    id: "style",
    group: "Structure",
    title: "Pick a structure",
    lede: "Name the forces first: team size, how often parts change, what must never break. Then pick the simplest style that carries them.",
    steps: [
      "Layered or modular monolith: the default for one team and one deploy.",
      "Ports and adapters: when outside systems change more often than the rules.",
      "Event-driven or services: only when separate deploys are a real need.",
      "ubench-convert scores a catalog of 32 patterns and writes why each was chosen or rejected.",
    ],
  },
  {
    id: "layers",
    group: "Structure",
    title: "The layers table",
    lede: "One table in the plan says which folder is which layer and what it may import. arch.py checks the real imports against it.",
    code: "## Layers\n| layer    | folders        | may import       |\n|----------|----------------|------------------|\n| delivery | app/, api/     | rules, infra     |\n| rules    | lib/billing/   | (nothing)        |\n| infra    | lib/db/        | rules            |",
  },
  {
    id: "machines",
    group: "Structure",
    title: "State machines",
    lede: "Every thing with a status gets a table: states, events, guards and the moves between them. machine.py finds holes: a state with no way out, an end state nothing reaches.",
    code: "## Machine: Invite\nstart: sent\nend: accepted, expired\n| from | event   | guard          | to       |\n|------|---------|----------------|----------|\n| sent | accept  | token is valid | accepted |\n| sent | timeout |                | expired  |",
  },
  {
    id: "owner",
    group: "Structure",
    title: "One owner function",
    lede: "Each machine has one function that changes its status. Nothing else writes that field. This stops two code paths from disagreeing about the state.",
    steps: [
      "A new move is a table row first.",
      "Then a red test for the nearest illegal move.",
      "Then the change inside the owner function.",
    ],
  },
  {
    id: "gates",
    group: "Structure",
    title: "The gate ledger",
    lede: "GATES.md lists every command that must pass. A stop hook will not let the agent end the run while one fails.",
    code: "python3 $S/gates.py lint GATES.md\npython3 $S/gates.py run GATES.md",
  },
  {
    id: "plan",
    group: "The four skills",
    title: "ubench-plan",
    lede: "Turns a request into a checked plan. It writes no product code.",
    steps: [
      "Discover: read the repo, write 01-brief.md, stop for your yes.",
      "Grill: question rounds until every decision is made. Output: 02-decisions.md.",
      "Design: glossary, layers table, state machines, stories, test plan, GATES.md.",
      "Verify: gates.py plan reads 0 and climb.py status prints PROVEN.",
    ],
  },
  {
    id: "build",
    group: "The four skills",
    title: "ubench-build",
    lede: "Builds the plan in vertical slices. Every slice starts with a test you saw fail.",
    steps: [
      "Orient: arch.py and machine.py read 0 before any code.",
      "Slices: red, green, refactor, then climb.py try.",
      "Prove: property tests, model checks and mutation testing.",
      "Clean and review: shape scan at 0, security scan worked through.",
      "Finish: gates.py run passes and status prints PROVEN.",
    ],
  },
  {
    id: "hunt",
    group: "The four skills",
    title: "ubench-bug-hunter",
    lede: "Finds real bugs. A suspect is not a bug until it has a reproduction someone else can run.",
    steps: [
      "Map every stateful thing and every writer of each state field.",
      "Hunt: implicit machines, races, handoffs, tests that lie, known holes.",
      "Reproduce each suspect as a failing test, joined to one locked score.",
      "Fix cause-first. The tracker refuses a fix while its test still fails.",
    ],
  },
  {
    id: "convert",
    group: "The four skills",
    title: "ubench-convert",
    lede: "Measures a whole codebase and moves it to a sound structure. Same language, same behaviour, less code.",
    steps: [
      "Evaluate: inventory, core issues by root cause, patterns, before and after, kill list.",
      "Plan: hands the folder to ubench-plan.",
      "Build: hands each area to ubench-build, one at a time.",
      "It stops for your yes at the end of every phase.",
    ],
  },
  {
    id: "which",
    group: "The four skills",
    title: "Which skill, when",
    lede: "Pick by what you have, not by size.",
    steps: [
      "An idea, no code yet: ubench-plan.",
      "A plan folder or a clear small change: ubench-build.",
      "Code that misbehaves, or code you do not trust: ubench-bug-hunter.",
      "A codebase that is hard to change everywhere: ubench-convert.",
    ],
  },
  {
    id: "new-product",
    group: "New code",
    title: "Start a new product",
    lede: "Plan first. arch.py fresh tells the planner there is no code yet, so it proposes a default stack you can refuse.",
    code: "/ubench-plan a booking app for small clinics\n# answer the question rounds, then\n/ubench-build ubench-plan/01-booking-app",
  },
  {
    id: "feature",
    group: "New code",
    title: "Add a feature",
    lede: "In an existing repo the planner reads today's style, words and state tables first. The plan fits them.",
    steps: [
      "Run ubench-plan with the feature in one sentence.",
      "Check the brief: outcome, non-goals, acceptance criteria.",
      "Run ubench-build on the folder it made.",
    ],
  },
  {
    id: "first-scan",
    group: "Existing codebases",
    title: "First scan",
    lede: "Four commands, no agent needed. Run them on any repo to see where you stand.",
    code: "python3 $S/scan.py shape src\npython3 $S/scan.py security .\npython3 $S/ui.py react .\npython3 $S/ui.py slop .",
  },
  {
    id: "read",
    group: "Existing codebases",
    title: "Read the scores",
    lede: "Each scan ends in one count and, for screens, a score out of 100. High findings first, then medium.",
    steps: [
      "problems: N is what the locked checks use. 0 is the target.",
      "score: N/100 is for reading, not for gates.",
      "Every finding names file:line and the reason in one line.",
    ],
  },
  {
    id: "false",
    group: "Existing codebases",
    title: "False alarms",
    lede: "A scanner reads patterns, not intent. When a finding is wrong, add an ignore line with the reason. The count stays honest and the next run skips it.",
    steps: [
      "Read the code at file:line first.",
      "Wrong: ignore it with a reason. The scan prints how many were ignored.",
      "Right: it becomes a red test, then a fix.",
    ],
  },
  {
    id: "rebuild",
    group: "Existing codebases",
    title: "Rebuild a codebase",
    lede: "Run ubench-convert on the root. It writes architecture-redesign/ in a numbered folder, then hands it to plan and build.",
    code: "/ubench-convert .",
    steps: [
      "00-scope.md: what is in and out, and the measure commands. Locked once you agree.",
      "01-inventory.md and 02-core-issues.md: the map and the root causes.",
      "03-patterns.md and 04-before-after.md: the target structure.",
      "05-kill-list.md and 06-roadmap.md: what goes, and in what order.",
    ],
  },
  {
    id: "pin",
    group: "Existing codebases",
    title: "Pin behaviour first",
    lede: "No code moves until a test of today's behaviour is green. Then a move that changes behaviour turns that test red at once.",
  },
  {
    id: "kill",
    group: "Existing codebases",
    title: "The kill list",
    lede: "Dead code, copies, special cases, tests that cannot fail, suppressions and stale comments. Each item goes, or stays with a written reason.",
  },
  {
    id: "measure",
    group: "Existing codebases",
    title: "Measure before and after",
    lede: "The same commands run before the first move and after each area. The size aim is up to 50% fewer lines. It is a report, never a bar.",
    code: "python3 $S/arch.py check 04-before-after.md .\npython3 $S/scan.py shape src\n# add one row to 04-before-after.md per area: boundary, shape, lines",
  },
  {
    id: "ex-repo",
    group: "Worked example",
    title: "Worked example: the repo",
    lede: "We ran the scripts on shadcn-ui/taxonomy at commit 298a885 (2026-04-20), a public Next.js app. Every output line below is copied from that run.",
    code: "git clone https://github.com/shadcn-ui/taxonomy\ncd taxonomy && git checkout 298a885",
  },
  {
    id: "ex-react",
    group: "Worked example",
    title: "React scan",
    lede: "One high finding and six medium. The high one is a false alarm: the effect at components/toc.tsx:43 cleans up with unobserve().",
    out: {
      cmd: "ui.py react .",
      lines: [
        b("high   state/effect-no-cleanup  components/toc.tsx:43"),
        d("       the effect starts an observer and never stops it"),
        b("medium state/index-key  components/main-nav.tsx:34"),
        b("medium state/index-key  components/mobile-nav.tsx:32"),
        b("medium state/index-key  components/nav.tsx:27"),
        b("medium state/index-key  components/sidebar-nav.tsx:19"),
        b("medium state/index-key  components/sidebar-nav.tsx:46"),
        b("medium state/index-key  components/toc.tsx:94"),
        d("files: 131"),
        b("react problems: 7"),
        p("react score: 66/100"),
      ],
    },
  },
  {
    id: "ex-ui",
    group: "Worked example",
    title: "Screen scan",
    // preprgate-disable-next-line transition-all
    lede: "Four focus rings removed with nothing in their place, and transition-all on many components.",
    out: {
      cmd: "ui.py slop .",
      lines: [
        b("high   a11y/focus-hidden  components/ui/command.tsx:49"),
        b("high   a11y/focus-hidden  components/ui/popover.tsx:22"),
        b("medium motion/no-calm-mode  components/billing-form.tsx:1"),
        b("medium motion/animate-everything  components/ui/sheet.tsx:48"),
        b("low    look/side-bar  components/callout.tsx:17"),
        d("files: 97"),
        b("ui problems: 16"),
        p("ui score: 15/100"),
      ],
    },
  },
  {
    id: "ex-security",
    group: "Worked example",
    title: "Security scan",
    lede: "Nothing found, and nothing hidden by a baseline. A clean result prints the same way as a bad one.",
    out: { cmd: "scan.py security .", lines: [d("files: 168  in baseline: 0"), k("security problems: 0")] },
  },
  {
    id: "ex-machine",
    group: "Worked example",
    title: "The subscription machine",
    lede: "machine.py checks a table, not code. This table was written by reading the code in app/api/webhooks/stripe/route.ts, which handles only checkout.session.completed and invoice.payment_succeeded. We added the end state cancelled. Nothing reaches it, so no subscription in this app ever ends.",
    code: "## Machine: Subscription\nstart: free\nend: cancelled\nstored: free, active\n| from   | event                      | guard      | to     |\n|--------|----------------------------|------------|--------|\n| free   | checkout.session.completed | has userId | active |\n| active | invoice.payment_succeeded  |            | active |",
    out: {
      cmd: "machine.py check subscription.md",
      lines: [
        p("Subscription: 2 moves, 3 problem(s)"),
        b("PROBLEM end state 'cancelled' is not in the table"),
        b("PROBLEM state 'active' can never reach an end state"),
        b("PROBLEM state 'free' can never reach an end state"),
        b("machine problems: 3"),
      ],
    },
  },
]

const MORE: Section[] = [
  { id: "plan-brief", group: "", title: "The brief", lede: "Sample brief, not from a real run. 01-brief.md is the contract. You confirm it, then it is locked: later steps cannot quietly change the goal.",
    code: "## Outcome\nTeam owners can invite people by email.\n## Constraints\nInvites expire after 7 days.\n## Non-goals\nNo bulk CSV import.\n## Acceptance criteria\n- An invite link works once.\n- An expired link shows a clear error." },
  { id: "plan-grill", group: "", title: "Question rounds", lede: "Sample questions, not from a real run. The planner asks numbered questions, each with a recommended answer. You can reply 'yes to all' or change one. It never asks what it can read in the code.",
    code: "1. Who can send invites? Recommended: owners and admins.\n2. What happens to a second invite to the same email? Recommended: resend the first.\n3. Does accepting need a login? Recommended: yes, or sign up first." },
  { id: "plan-files", group: "", title: "The plan files", lede: "A finished plan folder has these files. ubench-build reads them in this order.",
    steps: ["01-brief.md and 02-decisions.md: what and why.", "03-glossary.md: one word per thing.", "04-architecture.md: the style and the layers table.", "05-state-machines.md: every status, as a table.", "06-user-stories.md, 08-solution.md, 09-test-plan.md: what to build and how to prove it.", "GATES.md and Tasks.md: the commands that must pass, and one row per slice."] },
  { id: "plan-verify", group: "", title: "Check the plan", lede: "The plan is done when the script says so, not when the agent says so.",
    code: "python3 $S/climb.py status plan-team-invites\n# done only when this prints PROVEN" },
  { id: "build-slice", group: "", title: "One slice, red to green", lede: "A slice is a thin cut through every layer: route, rule, database, screen. It starts with a test that fails for the right reason.",
    code: "python3 $S/tracker.py set Tasks.md T3 doing\n# write the failing test, see it fail\npython3 $S/climb.py try invites \"T3: accept link marks invite used\"\npython3 $S/tracker.py set Tasks.md T3 done \"climb step 4: 3 -> 2\"" },
  { id: "build-screens", group: "", title: "Screens", lede: "Design system first. Then empty, loading and error states. Then a real browser check. Both screen scans must read 100.",
    code: "python3 $S/ui.py react .\npython3 $S/ui.py slop ." },
  { id: "build-prove", group: "", title: "Deep checks", lede: "Tests you wrote can share your blind spots. These three find what they miss.",
    steps: ["Property tests: random event sequences against each state table.", "Model checks with npx everystate: two users, a retry, a crash in the middle.", "Mutation testing: flip a line in the code. A test that still passes is a missing test."] },
  { id: "build-clean", group: "", title: "Clean and review", lede: "Behaviour stays the same. The shape scan reads 0 on touched files, and the security scan is worked through finding by finding.",
    code: "python3 $S/scan.py shape src/invites\npython3 $S/scan.py security .\npython3 $S/gates.py run GATES.md" },
  { id: "hunt-map", group: "", title: "Map before you hunt", lede: "List every stateful thing, every place that writes its status, and every job, queue, timer and outside call. Bugs live where two of these meet.",
    steps: ["Rank areas by harm: money, sends, data loss, access.", "Rebuild each hidden state machine as a table and run machine.py check.", "Look for two actors, a second click, a retried job, a crash halfway."] },
  { id: "hunt-repro", group: "", title: "Reproduce each suspect", lede: "Every suspect is a row in bugs.csv. It becomes a bug only with a command that fails now and passes once fixed.",
    code: "python3 $S/tracker.py bug bugs.csv area=billing issue=\"cancel never recorded\"\npython3 $S/tracker.py bugset bugs.csv B1 status=reproduced how_reproduced=\"pytest tests/test_cancel.py\"" },
  { id: "hunt-fix", group: "", title: "Fix cause-first", lede: "Answer six questions about the cause before any edit. Fix where every caller passes through. The tracker refuses 'fixed' while the reproduction still fails.",
    code: "python3 $S/climb.py try hunt \"B1: handle customer.subscription.deleted\"\npython3 $S/tracker.py bugset bugs.csv B1 status=fixed" },
  { id: "convert-scope", group: "", title: "Lock the scope", lede: "00-scope.md names the root, what is out, and the exact measure commands. Once you agree it is locked, so before and after are measured the same way." },
  { id: "convert-issues", group: "", title: "Core issues by root cause", lede: "Each pain is traced back to its cause with file:line evidence. Often one fix sits behind many problems: a status written from five places, one module everything imports." },
  { id: "convert-roadmap", group: "", title: "Roadmap, one area at a time", lede: "06-roadmap.md lists areas in order. Each area: pin its behaviour, move it behind its owner, delete what the kill list names, clean. Then you approve the next one." },
]

const GROUP_OF: Record<string, string> = {
  what: "Get started", install: "Get started", call: "Get started", scripts: "Get started", proof: "Get started", folders: "Get started", which: "Get started",
  plan: "ubench-plan", "new-product": "ubench-plan", feature: "ubench-plan", "plan-brief": "ubench-plan", "plan-grill": "ubench-plan", style: "ubench-plan", layers: "ubench-plan", machines: "ubench-plan", owner: "ubench-plan", "plan-files": "ubench-plan", "plan-verify": "ubench-plan",
  build: "ubench-build", "build-slice": "ubench-build", gates: "ubench-build", "build-screens": "ubench-build", "build-prove": "ubench-build", "build-clean": "ubench-build",
  hunt: "ubench-bug-hunter", "first-scan": "ubench-bug-hunter", read: "ubench-bug-hunter", "hunt-map": "ubench-bug-hunter", "hunt-repro": "ubench-bug-hunter", false: "ubench-bug-hunter", "hunt-fix": "ubench-bug-hunter",
  "ex-repo": "ubench-bug-hunter", "ex-react": "ubench-bug-hunter", "ex-ui": "ubench-bug-hunter", "ex-security": "ubench-bug-hunter", "ex-machine": "ubench-bug-hunter",
  convert: "ubench-convert", rebuild: "ubench-convert", "convert-scope": "ubench-convert", "convert-issues": "ubench-convert", pin: "ubench-convert", kill: "ubench-convert", "convert-roadmap": "ubench-convert", measure: "ubench-convert",
}
const ORDER = Object.keys(GROUP_OF)
const ALL = [...SECTIONS_RAW, ...MORE]
export const SECTIONS: Section[] = ORDER.map((id) => ({ ...ALL.find((s) => s.id === id)!, group: GROUP_OF[id] }))

export const INTRO: Record<string, { tag: string; line: string; when: string }> = {
  "Get started": { tag: "00", line: "Install once. Learn how proof works.", when: "Read this first." },
  "ubench-plan": { tag: "01", line: "Turn an idea into a checked plan.", when: "You have an idea, no code yet." },
  "ubench-build": { tag: "02", line: "Build the plan, test first, until the score reads 0.", when: "You have a plan or a clear change." },
  "ubench-bug-hunter": { tag: "03", line: "Find real bugs. Prove each one. Fix it.", when: "Code misbehaves, or you do not trust it." },
  "ubench-convert": { tag: "04", line: "Move a whole codebase to a sound structure.", when: "Everything is hard to change." },
}
