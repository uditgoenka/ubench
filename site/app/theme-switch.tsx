"use client"

import { useSyncExternalStore } from "react"
import { Switch, SwitchThumb } from "@ui-sdk/react/switch"

const root = () => document.documentElement

function subscribe(onChange: () => void) {
  const watch = new MutationObserver(onChange)
  watch.observe(root(), { attributes: true, attributeFilter: ["data-theme"] })
  return () => watch.disconnect()
}

export function ThemeSwitch() {
  const dark = useSyncExternalStore(
    subscribe,
    () => root().dataset.theme === "dark",
    () => false,
  )

  function toggle(next: boolean) {
    if (next) root().dataset.theme = "dark"
    else delete root().dataset.theme
    try {
      localStorage.setItem("theme", next ? "dark" : "light")
    } catch {
      // storage blocked: the switch still works for this visit
    }
  }

  return (
    <label className="theme-switch">
      <Switch className="knob" data-theme-switch checked={dark} onCheckedChange={toggle}>
        <SwitchThumb className="knob-thumb" />
      </Switch>
      Dark mode
    </label>
  )
}
