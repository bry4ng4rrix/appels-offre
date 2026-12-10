import { Suspense } from "react"

import { FormulaireInscription } from "@/components/entree/formulaires"
import { clientGoogle } from "@/lib/api/serveur"
import { titre } from "@/lib/i18n/serveur"

export const generateMetadata = titre("inscription", "/inscription")

export default function PageInscription() {
  return (
    <Suspense fallback={<FormulaireInscription />}>
      <Inscription />
    </Suspense>
  )
}

async function Inscription() {
  return <FormulaireInscription google={await clientGoogle()} />
}
