import type { MetadataRoute } from "next"

// Pages reservees aux comptes (proxy.ts redirige vers /connexion) : inutile de les explorer.
const PRIVEES = ["/offres", "/pour-vous", "/profil", "/notifications", "/abonnement", "/compte", "/admin"]

export default function robots(): MetadataRoute.Robots {
  return {
    rules: { userAgent: "*", allow: "/", disallow: [...PRIVEES, ...PRIVEES.map((c) => `/*${c}`), "/bff/", "/sortie"] },
    sitemap: `${process.env.SITE_URL ?? "http://localhost:3000"}/sitemap.xml`,
  }
}
