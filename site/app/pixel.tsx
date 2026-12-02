"use client"

import { usePathname } from "next/navigation"
import Script from "next/script"
import { useEffect, useRef } from "react"
import inline from "./data/inline.json"

const ID = "973741582254446"
const BEACON = `https://www.facebook.com/tr?id=${ID}&ev=PageView&noscript=1`
const HIDDEN = { display: "none" }

declare global {
  interface Window {
    fbq?: (...args: unknown[]) => void
  }
}

export function Pixel() {
  const path = usePathname()
  const first = useRef(true)

  useEffect(() => {
    if (first.current) {
      first.current = false
      return
    }
    window.fbq?.("track", "PageView")
  }, [path])

  return (
    <>
      <Script id="meta-pixel" strategy="afterInteractive">
        {`${inline.pixel}fbq('init','${ID}');fbq('track','PageView');`}
      </Script>
      <noscript>
        <img height="1" width="1" style={HIDDEN} alt="" src={BEACON} />
      </noscript>
    </>
  )
}
