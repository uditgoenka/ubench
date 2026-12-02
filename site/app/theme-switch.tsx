"use client"

import { useSyncExternalStore } from "react"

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

  function toggle() {
    if (dark) delete root().dataset.theme
    else root().dataset.theme = "dark"
    try {
      localStorage.setItem("theme", dark ? "light" : "dark")
    } catch {
      // storage blocked: the switch still works for this visit
    }
  }

  return (
    <button
      type="button"
      className="theme-switch"
      data-theme-switch
      aria-pressed={dark}
      onClick={toggle}
    >
      <span className="knob" aria-hidden="true" />
      Dark mode
    </button>
  )
}
