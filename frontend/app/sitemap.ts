import type { MetadataRoute } from "next"

import { LANGUES, adresse, adresses } from "@/lib/i18n/langues"

// Les pages ouvertes sans compte, chacune dans les 14 langues.
const PUBLIQUES = ["/", "/carte", "/inscription", "/connexion", "/confidentialite", "/conditions", "/mentions-legales"]

export default function sitemap(): MetadataRoute.Sitemap {
  const site = process.env.SITE_URL ?? "http://localhost:3000"
  return PUBLIQUES.flatMap((chemin) => {
    const languages = Object.fromEntries(Object.entries(adresses(chemin)).map(([l, a]) => [l, site + a]))
    return LANGUES.map((l) => ({ url: site + adresse(l, chemin), alternates: { languages } }))
  })
}
