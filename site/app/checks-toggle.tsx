"use client"

import { useState, type ReactNode } from "react"
import { Switch, SwitchThumb } from "@ui-sdk/react/switch"

export function ChecksToggle({ children }: { children: ReactNode }) {
  const [on, setOn] = useState(true)
  return (
    <div className="catch-wrap" data-checks={on ? "on" : "off"}>
      <label className="switch">
        <Switch className="switch-track" data-checks-toggle checked={on} onCheckedChange={setOn}>
          <SwitchThumb className="switch-thumb" />
        </Switch>
        Checks
      </label>
      {children}
    </div>
  )
}
