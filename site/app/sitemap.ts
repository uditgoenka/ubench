import type { MetadataRoute } from "next"
import { SITE } from "./content"

export default function sitemap(): MetadataRoute.Sitemap {
  return ["", "/skills", "/docs", "/guide"].map((p) => ({ url: SITE + p, changeFrequency: "weekly", priority: p ? 0.8 : 1 }))
}
