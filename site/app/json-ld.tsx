export function JsonLd({ data }: { data: object }) {
  const html = { __html: JSON.stringify(data).replace(/</g, "\\u003c") }
  return <script type="application/ld+json" dangerouslySetInnerHTML={html} /> // ubench-ignore: escaped
}
