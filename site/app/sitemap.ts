import type { MetadataRoute } from "next"
import { SITE } from "./content"

const PATHS = ["", "/skills", "/docs", "/guide", "/slop", "/benchmark"]

export default function sitemap(): MetadataRoute.Sitemap {
  return PATHS.map((p) => ({ url: SITE + p, changeFrequency: "weekly", priority: p ? 0.8 : 1 }))
}
