import type { Metadata } from "next"
import localFont from "next/font/local"
import { OG_IMAGES, SITE } from "./content"
import { AGENT, alternates } from "./page-data"
import inline from "./data/inline.json"
import { Footer } from "./footer"
import "./globals.css"
import "./legacy.css"
import { Header } from "./header"
import { Pixel } from "./pixel"
import { HelloBar } from "./sponsor"

const satoshi = localFont({
  src: "./fonts/Satoshi-Variable.woff2",
  weight: "300 900",
  variable: "--font-satoshi",
  display: "swap",
})

const THEME = { __html: inline.theme }
const WEBMCP = { __html: inline.webmcp }

const DESCRIPTION =
  "Four open source skills for Claude Code and Codex. " +
  "Plan it, build it, hunt the bugs, with a script that checks every claim."

export const metadata: Metadata = {
  metadataBase: new URL(SITE),
  title: {
    default: "ubench: agent skills to plan, build and hunt bugs with proof",
    template: "%s | ubench",
  },
  description: DESCRIPTION,
  openGraph: { type: "website", siteName: "ubench", images: OG_IMAGES },
  twitter: { card: "summary_large_image", images: ["/og.png"] },
  alternates: alternates("home"),
  keywords: ["agent skills","Claude Code","Codex","planning","bug hunting","test-first","proof scripts"],
  other: {
    "agent:instructions": AGENT.instructions,
    "agent:endpoint": AGENT.endpoint,
    "agent:method": AGENT.method,
    "agent:documentation": AGENT.documentation,
  },
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={satoshi.variable} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={THEME} /* ubench-ignore: a fixed string */ />
        <script dangerouslySetInnerHTML={WEBMCP} /* ubench-ignore: a fixed string */ />
      </head>
      <body>
        <HelloBar />
        <Header />
        <main>{children}</main>
        <Footer />
        <Pixel />
      </body>
    </html>
  )
}
