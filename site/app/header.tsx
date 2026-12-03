import { Button } from "@ui-sdk/react/button"
import { REPO } from "./content"
import icons from "./data/icons.json"
import { Brand } from "./logo"
import { NavLinks } from "./nav-links"

const GitHubMark = () => (
  <svg viewBox="0 0 16 16" aria-hidden="true">
    <path d={icons.github} />
  </svg>
)

export const Header = () => (
  <header className="top">
    <div className="wrap top-row">
      <Brand />
      <NavLinks />
      <Button className="gh-pill" render={<a href={REPO} data-gh-pill />}>
        <GitHubMark />
        GitHub
      </Button>
    </div>
  </header>
)
