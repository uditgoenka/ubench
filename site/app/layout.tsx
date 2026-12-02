import type { Metadata } from "next"
import { Albert_Sans, Alumni_Sans } from "next/font/google"
import { OG_IMAGES, SITE } from "./content"
import inline from "./data/inline.json"
import { Footer } from "./footer"
import "./globals.css"
import "./legacy.css"
import { Header } from "./header"
import { Pixel } from "./pixel"

const display = Alumni_Sans({ subsets: ["latin"], variable: "--font-display", display: "swap" })
const body = Albert_Sans({ subsets: ["latin"], variable: "--font-body", display: "swap" })

const THEME = { __html: inline.theme }

const DESCRIPTION =
  "Four open source skills for Claude Code and Codex. " +
  "Plan it, build it, hunt the bugs, with a script that checks every claim."

export const metadata: Metadata = {
  metadataBase: new URL(SITE),
  title: {
    default: "ubench: agent skills that plan, build and hunt bugs with proof",
    template: "%s | ubench",
  },
  description: DESCRIPTION,
  openGraph: { type: "website", siteName: "ubench", images: OG_IMAGES },
  twitter: { card: "summary_large_image", images: ["/og.png"] },
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={display.variable + " " + body.variable} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={THEME} /* ubench-ignore: a fixed string */ />
      </head>
      <body>
        <Header />
        <main>{children}</main>
        <Footer />
        <Pixel />
      </body>
    </html>
  )
}
