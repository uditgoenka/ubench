import { SPONSOR } from "./content"

const ALT = "60dB Token Factory: unlimited tokens, one flat price, no token metering"

export function Sponsor() {
  return (
    <section className="wrap sponsor" aria-label="Sponsor">
      <p className="eyebrow">Sponsored by</p>
      <a href={SPONSOR}>
        <img src="/60db-token-factory-banner.svg" alt={ALT} width={830} height={180} />
      </a>
    </section>
  )
}
