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

export const HeroTicket = () => (
  <a className="hero-ticket" href={SPONSOR} rel="sponsored" data-hero-sponsor>
    <span className="ht-main">
      <span className="ht-tag">Sponsor</span>
      <b>60dB Token Factory</b>
      <span className="ht-line">Unlimited tokens. One flat price.</span>
    </span>
    <span className="ht-side">
      <span className="ht-price">
        <b>$200</b> per seat / month
      </span>
      <span className="ht-go">Buy seats</span>
    </span>
  </a>
)

const Ticket = ({ phoneAt }: { phoneAt: string }) => (
  <picture>
    <source
      media={`(max-width: ${phoneAt})`}
      srcSet="/60db-token-factory-banner-phone.svg"
      width={640}
      height={560}
    />
    <img src="/60db-token-factory-banner.svg" alt={ALT} width={1280} height={320} />
  </picture>
)

export function Sponsor({ inset = false }: { inset?: boolean }) {
  return (
    <section className={inset ? "sponsor" : "wrap sponsor"} aria-label="Sponsor" data-sponsor>
      <p className="eyebrow">Sponsored by</p>
      <a href={SPONSOR} rel="sponsored">
        <Ticket phoneAt={inset ? "1100px" : "700px"} />
      </a>
    </section>
  )
}
