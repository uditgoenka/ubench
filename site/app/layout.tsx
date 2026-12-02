import type { Metadata } from "next"
import Link from "next/link"
import { OG_IMAGES, REPO, SITE, SPONSOR } from "./content"
import "./globals.css"
import { Logo } from "./logo"
import { Pixel } from "./pixel"
import { ThemeSwitch } from "./theme-switch"

const SAVED_THEME = `try{if(localStorage.getItem("theme")==="dark")document.documentElement.setAttribute("data-theme","dark")}catch(e){}`

export const metadata: Metadata = {
  metadataBase: new URL(SITE),
  title: { default: "ubench: agent skills that plan, build and hunt bugs with proof", template: "%s | ubench" },
  description:
    "Four open source skills for Claude Code and Codex. Plan it, build it, hunt the bugs, with a script that checks every claim.",
  openGraph: { type: "website", siteName: "ubench", images: OG_IMAGES },
  twitter: { card: "summary_large_image", images: ["/og.png"] },
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        {/* ubench-ignore: SAVED_THEME is a fixed string in this file with no user input; it must run before paint */}
        <script dangerouslySetInnerHTML={{ __html: SAVED_THEME }} />
      </head>
      <body>
        <header className="top">
          <div className="wrap row">
            <Link href="/" className="brand" aria-label="ubench home">
              <Logo />
              <span>ubench</span>
            </Link>
            <nav aria-label="Main">
              <Link href="/skills">Skills</Link>
              <Link href="/docs">Docs</Link>
              <Link href="/guide">Guide</Link>
              <a href={REPO}>GitHub</a>
            </nav>
          </div>
        </header>
        <main>{children}</main>
        <footer className="foot">
          <div className="wrap cols">
            <div>
              <Link href="/" className="brand">
                <Logo />
                <span>ubench</span>
              </Link>
              <p className="muted">Plan it. Build it. Hunt the bugs. With proof at every step.</p>
              <ThemeSwitch />
            </div>
            <div>
              <h2>Resources</h2>
              <Link href="/skills">Skills</Link>
              <Link href="/docs">Docs</Link>
              <Link href="/guide">Guide</Link>
            </div>
            <div>
              <h2>Project</h2>
              <a href={REPO}>GitHub</a>
              <a href={REPO + "/blob/main/LICENSE"}>Apache 2.0 license</a>
              <a href={SPONSOR}>Sponsor: 60dB</a>
            </div>
          </div>
        </footer>
        <Pixel />
      </body>
    </html>
  )
}
