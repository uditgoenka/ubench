import { SPONSOR } from "./content"

const ALT = "60dB Token Factory: unlimited tokens, one flat price, no token metering"

export const HelloBar = () => (
  <a className="hello" href={SPONSOR} rel="sponsored">
    <span className="hello-tag">Sponsor</span>
    <b>60dB Token Factory</b>
    <span className="hello-more">Unlimited tokens. One flat price.</span>
    <span className="hello-go">Buy seats</span>
  </a>
)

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
