"use client"

import { Button } from "@ui-sdk/react/button"
import { useState } from "react"

export function CopyButton({ text }: { text: string }) {
  const [done, setDone] = useState(false)
  const copy = async () => {
    await navigator.clipboard.writeText(text)
    setDone(true)
    setTimeout(() => setDone(false), 1500)
  }

  return (
    <Button className="copy" onClick={copy}>
      {done ? "Copied" : "Copy"}
    </Button>
  )
}
