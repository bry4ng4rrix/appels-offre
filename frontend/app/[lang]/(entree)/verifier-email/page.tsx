import { Suspense } from "react"

import { aplatir } from "@/components/app/page"
import { FormulaireVerifierEmail } from "@/components/entree/formulaires"
import { titre } from "@/lib/i18n/serveur"

export const generateMetadata = titre("inscription")

/** Lien de l'email de confirmation envoye par Django (HEADLESS_FRONTEND_URLS). */
export default function PageVerifierEmail({ searchParams }: PageProps<"/[lang]/verifier-email">) {
  return (
    <Suspense fallback={<FormulaireVerifierEmail cle="" />}>
      <Verifier searchParams={searchParams} />
    </Suspense>
  )
}

async function Verifier({ searchParams }: Pick<PageProps<"/[lang]/verifier-email">, "searchParams">) {
  return <FormulaireVerifierEmail cle={aplatir(await searchParams).cle ?? ""} />
}
