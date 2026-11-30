import { Suspense } from "react"

import { aplatir } from "@/components/app/page"
import { FormulaireNouveauMotDePasse } from "@/components/entree/formulaires"
import { titre } from "@/lib/i18n/serveur"

export const generateMetadata = titre("changerMdp")

/** Lien de l'email « mot de passe oublie » envoye par Django (HEADLESS_FRONTEND_URLS). */
export default function PageNouveauMotDePasse({ searchParams }: PageProps<"/[lang]/mot-de-passe-oublie/nouveau">) {
  return (
    <Suspense fallback={<FormulaireNouveauMotDePasse cle="" />}>
      <Nouveau searchParams={searchParams} />
    </Suspense>
  )
}

async function Nouveau({ searchParams }: Pick<PageProps<"/[lang]/mot-de-passe-oublie/nouveau">, "searchParams">) {
  return <FormulaireNouveauMotDePasse cle={aplatir(await searchParams).cle ?? ""} />
}
