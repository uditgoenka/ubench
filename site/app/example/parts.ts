export type Case = { title: string; story: string; prompt: string }
export type Play = { title: string; why: string; prompt: string }
export type Part = { id: string; group: string; tag: string; line: string; when: string; prompt: string; cases: Case[]; plays: Play[] }

export const PARTS: Part[] = [
  {
    "id": "start",
    "group": "Get started",
    "tag": "00",
    "line": "Install once. Learn how proof works.",
    "when": "Read this first. Five minutes.",
    "prompt": "Install ubench: git clone https://github.com/uditgoenka/ubench && cd ubench && ./install.sh\nThen list the four ubench skills you can call, and tell me which one fits this task: <describe your task>.",
    "cases": [
      {
        "title": "First install",
        "story": "As a developer new to ubench, I want one command to install it, so that my agent can call the skills today.",
        "prompt": "Run ./install.sh from the ubench folder, then show me the skills folder it wrote to."
      },
      {
        "title": "Pick the right skill",
        "story": "As a developer with a task in mind, I want to know which skill fits, so that I do not plan when I should hunt bugs.",
        "prompt": "Here is my task: <task>. Which ubench skill fits, and why? Answer in two lines."
      },
      {
        "title": "Resume old work",
        "story": "As a developer coming back after a break, I want to see open runs, so that I pick up where I stopped.",
        "prompt": "/ubench-build List my open ubench runs and where each one stopped."
      },
      {
        "title": "Prove it, do not trust it",
        "story": "As a reviewer, I want every 'done' to point at a printed line, so that I never take an agent's word for it.",
        "prompt": "Before you say done, show me the exact command and the line it printed that proves it."
      },
      {
        "title": "One tracker for every bug",
        "story": "As a lead, I want every bug in one CSV with how to reproduce it, so that no bug lives only in chat.",
        "prompt": "Start a bugs.csv for this repo. One row per bug: area, issue, how to reproduce, fix commit, prevention."
      }
    ],
    "plays": [
      {
        "title": "Ship in shadow, then enforce",
        "why": "On a large release we ran the new rules in shadow first and logged every would-be block. We switched to enforce only when the log was empty. Then we re-ran every test in enforce, because some had only ever passed in shadow.",
        "prompt": "/ubench-build Add <rule> in shadow mode first. Log every case it would block. Switch to enforce only when the log is empty, then re-run the tests in enforce."
      },
      {
        "title": "Every fix leaves a guard",
        "why": "Each of the 678 rows in our release tracker has a prevention field. Most of them name a test that now runs in CI. A fix with no guard comes back.",
        "prompt": "For each bug we fixed today, name the test or check that stops it coming back, and add it if it is missing."
      }
    ]
  },
  {
    "id": "plan",
    "group": "ubench-plan",
    "tag": "01",
    "line": "Turn an idea into a checked plan.",
    "when": "You have an idea, no code yet.",
    "prompt": "/ubench-plan I want to build <idea>. Users: <who>. Must have: <3 things>. Out of scope: <things>.\nGrill me with numbered questions before you write the plan. Stop only when the plan check prints 0 problems.",
    "cases": [
      {
        "title": "A new product",
        "story": "As a founder, I want my idea turned into a brief, stories and a test plan, so that the build has a clear finish line.",
        "prompt": "/ubench-plan New product: <one line>. Ask me questions first, then write the full plan folder."
      },
      {
        "title": "A feature in an old repo",
        "story": "As a developer on an existing app, I want a plan that fits the code I have, so that the feature does not fight the structure.",
        "prompt": "/ubench-plan Add <feature> to this repo. Read the current structure first and keep its borders."
      },
      {
        "title": "Model the states",
        "story": "As a developer with tricky statuses, I want every state and move in a table, so that no status can get stuck.",
        "prompt": "/ubench-plan List every status <thing> can have as a state machine table, then run machine.py check on it."
      },
      {
        "title": "Find hidden state machines",
        "story": "As a developer, I want status fields that change in many places found, so that I can give each one a single owner.",
        "prompt": "/ubench-plan Find every field that acts as a status. List every place that writes it, then draw it as a state machine table."
      },
      {
        "title": "Decide what is out of scope",
        "story": "As a founder, I want the plan to say what we will not build, so that the build does not grow while we work.",
        "prompt": "/ubench-plan Add a 'not doing' list to this plan, and the reason for each item."
      }
    ],
    "plays": [
      {
        "title": "One owner per state",
        "why": "Our worst bugs came from many files writing the same status field directly. The fix was one owner function per state, which checks every move against a table and rejects moves the table does not allow.",
        "prompt": "/ubench-plan For <entity>, design one owner function that makes every status change. List the allowed moves as a table and reject the rest."
      },
      {
        "title": "Plan the rollback before the merge",
        "why": "Before a big merge we wrote down the rollback steps and took a fresh backup a few minutes before each deploy. Nothing was left to guess at 2 a.m.",
        "prompt": "/ubench-plan Write the merge order, the backup step before each deploy, and the exact rollback for each step."
      }
    ]
  },
  {
    "id": "build",
    "group": "ubench-build",
    "tag": "02",
    "line": "Build it test first, until the score reads 0.",
    "when": "You have a plan or a clear change.",
    "prompt": "/ubench-build Build the plan in ubench-plan/<NN-slug>/ one vertical slice at a time, test first.\nLock the check before writing code. Do not call anything done until climb.py status prints PROVEN.",
    "cases": [
      {
        "title": "Build from a plan",
        "story": "As a developer with a ubench plan, I want it built slice by slice, so that each piece is proven before the next starts.",
        "prompt": "/ubench-build Continue ubench-plan/<NN-slug>/ from the next open task."
      },
      {
        "title": "A small clear change",
        "story": "As a developer with a one-line ask, I want a failing test first, so that I know the change really did something.",
        "prompt": "/ubench-build Change: <what>. Write the failing test first, then the fix."
      },
      {
        "title": "Clean the screens",
        "story": "As a developer shipping UI, I want React and screen slop found, so that the UI does not ship with known faults.",
        "prompt": "/ubench-build Run ui.py react . and ui.py slop . on the changed screens and fix what they print."
      },
      {
        "title": "Shrink an allowlist to zero",
        "story": "As a maintainer, I want old exceptions to only ever go down, so that the codebase gets cleaner with every PR.",
        "prompt": "/ubench-build Add an architecture test with an allowlist of current violations. It fails if the list grows. Then remove one entry at a time."
      },
      {
        "title": "Fail the deploy, not the user",
        "story": "As an operator, I want deploy to stop when a setting is missing, so that users never meet a half-configured app.",
        "prompt": "/ubench-build Make startup refuse to run when any required setting is missing, and list every expected key in a test."
      }
    ],
    "plays": [
      {
        "title": "A ratchet, not a big bang",
        "why": "We did not fix every raw write in one go. An architecture test held an allowlist of the old ones, and the list could only shrink. Each PR removed a few, and CI blocked any new one.",
        "prompt": "/ubench-build Add a ratchet test: it records today's violations of <rule>, fails on any new one, and fails if a fixed one is not removed from the list."
      },
      {
        "title": "Tests through the real path",
        "why": "Some tests passed because they mocked the very logger or join that was broken. We rewrote them to go through the real code, so a broken change now fails CI.",
        "prompt": "/ubench-build Find tests in <area> that mock the code under test. Rewrite the important ones to use the real path."
      }
    ]
  },
  {
    "id": "hunt",
    "group": "ubench-bug-hunter",
    "tag": "03",
    "line": "Find real bugs. Prove each one. Fix it.",
    "when": "Code misbehaves, or you do not trust it.",
    "prompt": "/ubench-bug-hunter Hunt bugs in <area or repo>. Rank areas by harm: money, sends, data, access.\nStay read-only on real data. Reproduce each suspect with a command before you call it a bug, record every one in bugs.csv, and ask me before fixing.",
    "cases": [
      {
        "title": "One known bug",
        "story": "As a developer with a bug report, I want the cause proven before a fix, so that the fix does not just hide it.",
        "prompt": "/ubench-bug-hunter Bug: <what users see>. Reproduce it with a failing command, then find the cause."
      },
      {
        "title": "Audit a whole repo",
        "story": "As a lead taking over code, I want the worst bugs ranked by harm, so that I fix the costly ones first.",
        "prompt": "/ubench-bug-hunter Audit this repo. Map every state, rank areas by harm, hunt the top three."
      },
      {
        "title": "Races and retries",
        "story": "As a developer with jobs and queues, I want double clicks and retries tested, so that nothing runs twice.",
        "prompt": "/ubench-bug-hunter Check <flow> for races: two actors, a retry, a crash in the middle."
      },
      {
        "title": "Settings that silently vanish",
        "story": "As an operator, I want missing settings caught at startup, so that a deploy never runs with half its config.",
        "prompt": "/ubench-bug-hunter List every setting the app reads. Check which ones have no default and are not checked at startup."
      },
      {
        "title": "Jobs that wait forever",
        "story": "As a developer, I want held or paused jobs that never wake up found, so that work does not stall without a sound.",
        "prompt": "/ubench-bug-hunter Find every state a job can enter but never leave. For each one, show the query that counts how many are stuck."
      }
    ],
    "plays": [
      {
        "title": "Count what cannot exist",
        "why": "Read-only counts on real data found bugs that no test showed: rows in a status that should already have moved on. Each count that was not zero became a bug with a reproduction.",
        "prompt": "/ubench-bug-hunter Write read-only queries that count combinations the rules forbid. Each count above zero is a suspect. Do not change any data."
      },
      {
        "title": "Retry storms hide one real bug",
        "why": "One error filled the logs thousands of times. It was a single race, and every retry repeated it. Fixing the first collision ended the storm.",
        "prompt": "/ubench-bug-hunter This error repeats many times in the logs: <error>. Find the first time it happened and the race behind it, not the retries."
      }
    ]
  },
  {
    "id": "convert",
    "group": "ubench-convert",
    "tag": "04",
    "line": "Move a whole codebase to a sound structure.",
    "when": "Everything is hard to change.",
    "prompt": "/ubench-convert Evaluate this codebase and propose a target structure.\nMeasure it first, name the core issues by root cause, write the before and after with a boundary table, and wait for my approval at every phase.",
    "cases": [
      {
        "title": "Untangle a monolith",
        "story": "As a team lead, I want clear borders between areas, so that one change stops breaking three others.",
        "prompt": "/ubench-convert Measure this repo and draw the borders it should have. No code changes yet."
      },
      {
        "title": "Shrink the code",
        "story": "As a maintainer, I want dead and duplicate code listed, so that we delete it with proof nothing breaks.",
        "prompt": "/ubench-convert Write a slop kill list for this repo with the proof for each item."
      },
      {
        "title": "Turn it into a roadmap",
        "story": "As a lead, I want the move split into issues, so that the team can ship it in small steps.",
        "prompt": "/ubench-convert Turn the approved before and after into ordered issues, smallest first."
      },
      {
        "title": "Move one area at a time",
        "story": "As a lead, I want the move done area by area, with each one merged and proven, so that we can stop at any point.",
        "prompt": "/ubench-convert Split the move into areas. For each one, list the files, the tests that prove it and the order to merge."
      },
      {
        "title": "Keep the docs true",
        "story": "As a new team member, I want the architecture diagrams to match the code, so that I can trust them.",
        "prompt": "/ubench-convert After each area, re-pin the diagrams to the current commit and list anything that no longer matches."
      }
    ],
    "plays": [
      {
        "title": "One local commit per area, one PR at the end",
        "why": "We built the change area by area as local commits, each with its own proof. Then we shipped it as one release, so users never saw half a migration.",
        "prompt": "/ubench-convert Plan each area as its own commit with its own check. Ship them together only when every check passes."
      },
      {
        "title": "Measure before and after",
        "why": "We counted raw writes, owners and allowlist entries before we started and after each area. The numbers showed the progress, and opinions did not decide it.",
        "prompt": "/ubench-convert Measure <metrics> now, write them down, and re-measure after each area."
      }
    ]
  }
]
