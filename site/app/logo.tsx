import Link from "next/link"

export const Logo = () => (
  <svg className="mark" viewBox="0 0 52 33" aria-hidden="true">
    <rect width="40" height="7" rx="3.5" />
    <rect x="6" y="13" width="40" height="7" rx="3.5" opacity=".75" />
    <rect x="12" y="26" width="40" height="7" rx="3.5" opacity=".5" />
  </svg>
)

export const Brand = () => (
  <Link href="/" className="brand" aria-label="ubench home">
    <Logo />
    <span>ubench</span>
  </Link>
)
