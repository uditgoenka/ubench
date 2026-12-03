import type { Metadata } from "next"
import "../slop/slop.css"
import { PARTS } from "./parts"
import { HEADS, PAGES } from "../page-data"
import { PageHead } from "../page-head"
import { Playbook } from "./playbook"
import { SECTIONS } from "./sections"
import "./example.css"

const { title, description } = PAGES.example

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
        title={HEADS.example.title}
        lede={HEADS.example.lede}
      />
      <Playbook parts={PARTS} sections={SECTIONS} />
    </>
  )
}
