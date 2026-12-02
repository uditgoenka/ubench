export const SITE = "https://ubench.dev"
export const REPO = "https://github.com/uditgoenka/ubench"
export const SPONSOR = "https://60db.ai/token-factory"
// Next replaces openGraph per page instead of merging it, so every page passes the image again
export const OG_IMAGES = [{ url: "/og.png", width: 1200, height: 630 }]

export type Skill = {
  name: string
  verb: string
  line: string
  phases: string[]
  leaves: string[]
  prompt: string
}

export const skills: Skill[] = [
  {
    name: "ubench-plan",
    verb: "Plan",
    line: "Turns an idea into a checked plan folder before any code exists.",
    phases: ["Discover", "Grill and design", "Verify and hand off"],
    leaves: [
      "A brief, a glossary and the decisions you made",
      "An architecture with a layer table that arch.py checks",
      "One state table per stateful thing, checked by machine.py",
      "User stories, a test plan, Tasks.md and GATES.md",
    ],
    prompt: "/ubench-plan add team invites with roles and an expiry date",
  },
  {
    name: "ubench-build",
    verb: "Build",
    line: "Builds the plan test-first, in thin slices, until a locked score hits its target.",
    phases: ["Orient", "Build slices", "Prove", "Clean", "Review", "Finish"],
    leaves: [
      "Code written red, green, refactor, one slice at a time",
      "A locked check the agent cannot edit to pass",
      "Property tests, model checks and mutation runs",
      "Every gate in GATES.md met, with the proof line written by a script",
    ],
    prompt: "/ubench-build ubench-plan/01-team-invites",
  },
  {
    name: "ubench-bug-hunter",
    verb: "Hunt",
    line: "Finds state bugs and race bugs in a repo you already have, then fixes each cause.",
    phases: ["Scope and map", "Hunt", "Reproduce", "Deep checks", "Fix", "Record and loop"],
    leaves: [
      "A bugs.csv row for every suspect",
      "A reproduction for every bug before any fix",
      "A cause, a proof and a prevention rule for every fix",
      "No row marked fixed without those three fields",
    ],
    prompt: "/ubench-bug-hunter the checkout and refund flow",
  },
  {
    name: "ubench-convert",
    verb: "Convert",
    line: "Moves a tangled codebase to a sound structure, asking you before each phase.",
    phases: ["Evaluate", "Plan", "Build"],
    leaves: [
      "A measured inventory of the code as it is",
      "Core issues grouped by root cause",
      "A before and after, picked from a catalog of 32 patterns",
      "A kill list, then a plan and a build through the other two skills",
    ],
    prompt: "/ubench-convert this repo: untangle the modules and cut dead code",
  },
]

export type Install = { id: string; label: string; code: string; note: string }

export const installs: Install[] = [
  {
    id: "claude",
    label: "Claude Code",
    code: "/plugin marketplace add uditgoenka/ubench\n/plugin install ubench@ubench",
    note: "You get the four skills and both hooks. Plugin skills carry the plugin name, so you type /ubench:ubench-plan.",
  },
  {
    id: "codex",
    label: "Codex",
    code: "codex plugin marketplace add uditgoenka/ubench\ncodex plugin add ubench@ubench",
    note: "You get the four skills. The hooks are tested in Codex only through the install script.",
  },
  {
    id: "npx",
    label: "npx",
    code: "npx skills add uditgoenka/ubench",
    note: "Copies the four skill folders into the agent you pick. No hooks.",
  },
  {
    id: "script",
    label: "Script",
    code: "git clone https://github.com/uditgoenka/ubench && cd ubench && ./install.sh",
    note: "Copies the skills to ~/.claude/skills and ~/.codex/skills and adds two hooks. Your settings are backed up first.",
  },
]

export const scripts: [string, string][] = [
  [
    "climb.py",
    "Keeps the score. Locks the check, keeps a win, undoes a loss, and says STUCK after three losses.",
  ],
  ["gates.py", "The done ledger. Runs each gate and writes the proof line itself."],
  [
    "tracker.py",
    "Makes run folders and tracks tasks and bugs. A bug cannot be fixed without proof fields.",
  ],
  ["machine.py", "Checks state tables for holes and writes a starter model for the model checker."],
  ["arch.py", "Checks the layer table against the real imports."],
  [
    "scan.py",
    "Reads touched files for hard-to-read shape, and the repo for security holes and leaked keys.",
  ],
  ["ui.py", "Scores screen source out of 100, twice: React health and a generated look."],
  ["hook.py", "Stops a turn from ending while gates are open, and blocks edits to a locked check."],
  ["star.py", "Asks once if you want to star ubench. It stars only after your yes."],
]

export const faq: [string, string][] = [
  [
    "What is ubench?",
    "Four agent skills for Claude Code and Codex: plan, build, bug hunter and convert. Each one runs a whole job from start to finish, and a script checks every claim the agent makes.",
  ],
  [
    "How does it know the work is done?",
    "A script runs a locked check and prints the score. Done means the script prints PROVEN. The agent cannot edit the check to make it pass.",
  ],
  [
    "Which agents does it work with?",
    "Claude Code and Codex are tested from start to finish. Other agents that read SKILL.md folders, such as OpenCode, can load the skills.",
  ],
  ["What does it need?", "Python 3 and git. The scripts use the standard library only."],
  [
    "Does it change my settings?",
    "Only the install script and the Claude Code plugin add hooks. The script backs up your settings files first.",
  ],
  ["Can I use one skill alone?", "Yes. Each skill carries its own copy of the scripts."],
  ["Is it free?", "Yes. ubench is open source under the Apache License 2.0."],
]
