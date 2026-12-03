import type { Metadata } from "next"
import "../slop/slop.css"
import { PARTS } from "./parts"
import { PageHead } from "../page-head"
import { Playbook } from "./playbook"
import { SECTIONS } from "./sections"
import "./example.css"

const title = "ubench playbook: get started with each skill, step by step"
const description =
  "A detailed guide to ubench, split by skill: get started, ubench-plan, ubench-build, ubench-bug-hunter and ubench-convert, with a worked example on shadcn-ui/taxonomy."

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: { canonical: "/example" },
  openGraph: { title, description, url: "/example" },
}

export default function Example() {
  return (
    <>
      <PageHead
        n="Playbook"
        title="Get started with ubench, one skill at a time"
        lede="Pick a skill. Copy the prompt. Open a step only when you need it."
      />
      <Playbook parts={PARTS} sections={SECTIONS} />
    </>
  )
}
