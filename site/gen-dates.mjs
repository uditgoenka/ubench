// Writes app/data/dates.json: the last commit date of the files behind each page.
import { execFileSync } from "node:child_process"
import { writeFileSync } from "node:fs"

const FILES = {
  home: ["app/page.tsx", "app/home-sections.tsx", "app/content.ts", "app/data/home.json", "app/data/hero.json"],
  skills: ["app/skills/page.tsx", "app/content.ts"],
  docs: ["app/docs/page.tsx", "app/page-data.ts", "app/content.ts"],
  guide: ["app/guide/page.tsx", "app/page-data.ts"],
  example: ["app/example/page.tsx", "app/example/parts.ts", "app/example/sections.ts", "app/example/playbook.tsx"],
  slop: ["app/slop/page.tsx", "app/page-data.ts", "app/data/rules.json", "app/data/specimens.json"],
  benchmark: ["app/benchmark/page.tsx", "app/data/benchmark.json"],
}

const last = (files) =>
  execFileSync("git", ["log", "-1", "--format=%cI", "--", ...files], { encoding: "utf8" }).trim() ||
  new Date().toISOString()

const dates = Object.fromEntries(Object.entries(FILES).map(([k, f]) => [k, new Date(last(f)).toISOString()]))
writeFileSync("app/data/dates.json", JSON.stringify(dates, null, 2) + "\n")
