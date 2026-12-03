import type { MetadataRoute } from "next"
import { pageUrl } from "./agent/markdown"
import { PAGE_KEYS, UPDATED } from "./page-data"

export default function sitemap(): MetadataRoute.Sitemap {
  return PAGE_KEYS.map((k) => ({ url: pageUrl(k), lastModified: UPDATED[k] }))
}
