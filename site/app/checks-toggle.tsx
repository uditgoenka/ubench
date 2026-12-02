"use client"

import { useState, type ReactNode } from "react"

export function ChecksToggle({ children }: { children: ReactNode }) {
  const [on, setOn] = useState(true)
  return (
    <div className="catch-wrap" data-checks={on ? "on" : "off"}>
      <button
        type="button"
        className="switch"
        data-checks-toggle
        aria-pressed={on}
        onClick={() => setOn(!on)}
      >
        <span className="switch-track" aria-hidden="true" />
        Checks {on ? "on" : "off"}
      </button>
      {children}
    </div>
  )
}
