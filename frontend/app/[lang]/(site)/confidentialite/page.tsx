import { PageLegale } from "@/components/vitrine/page-legale"
import { titre } from "@/lib/i18n/serveur"

export const generateMetadata = titre("confidentialite", "/confidentialite")

export default function Page() {
  return <PageLegale doc="confidentialite" />
}
