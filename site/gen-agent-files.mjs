// Writes public/.well-known: the four SKILL.md files, the agent-skills index with their sha256 digests, and the ARD catalog.
import { createHash } from "node:crypto"
import { mkdirSync, readFileSync, writeFileSync } from "node:fs"

const SITE = "https://ubench.dev"
const SKILLS = ["ubench-plan", "ubench-build", "ubench-bug-hunter", "ubench-convert"]
const QUERIES = {
  "ubench-plan": ["plan a feature before writing code", "write a spec with state machines and a test plan"],
  "ubench-build": ["build a feature test-first with proof", "implement a plan in vertical slices"],
  "ubench-bug-hunter": ["find race and state bugs in my repo", "audit a codebase for deep bugs"],
  "ubench-convert": ["re-architect an existing codebase", "untangle and shrink a messy codebase"],
}
const WK = "public/.well-known"
const now = new Date().toISOString()

const skills = SKILLS.map((name) => {
  const raw = readFileSync("../skills/" + name + "/SKILL.md")
  mkdirSync(WK + "/agent-skills/" + name, { recursive: true })
  writeFileSync(WK + "/agent-skills/" + name + "/SKILL.md", raw)
  const description = raw.toString("utf8").match(/^description: (.+)$/m)[1].trim()
  return {
    name,
    type: "skill-md",
    description,
    url: SITE + "/.well-known/agent-skills/" + name + "/SKILL.md",
    digest: "sha256:" + createHash("sha256").update(raw).digest("hex"),
  }
})
writeFileSync(
  WK + "/agent-skills/index.json",
  JSON.stringify({ $schema: "https://schemas.agentskills.io/discovery/0.2.0/schema.json", skills }, null, 2) + "\n",
)

const trustManifest = {
  identity: SITE,
  provenance: { source: "https://github.com/uditgoenka/ubench", publisher: SITE },
}
const entries = [
  ...skills.map((s) => ({
    identifier: "urn:air:ubench.dev:skill:" + s.name,
    displayName: s.name,
    type: "text/markdown",
    url: s.url,
    description: s.description,
    representativeQueries: QUERIES[s.name],
    updatedAt: now,
    trustManifest,
  })),
  {
    identifier: "urn:air:ubench.dev:search:docs",
    displayName: "ubench docs search",
    type: "text/markdown",
    url: SITE + "/.well-known/search",
    description: "Search the ubench.dev docs. GET with ?q=your words; returns Markdown results.",
    representativeQueries: ["how do I install ubench", "what does the proof script check"],
    updatedAt: now,
    trustManifest,
  },
]
const ard = JSON.stringify({ specVersion: "1.0", entries }, null, 2) + "\n"
writeFileSync(WK + "/ard.json", ard)
writeFileSync(WK + "/ai-catalog.json", ard)
