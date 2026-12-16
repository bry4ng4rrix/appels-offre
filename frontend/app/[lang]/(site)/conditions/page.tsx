import { PageLegale } from "@/components/vitrine/page-legale"
import { titre } from "@/lib/i18n/serveur"

export const generateMetadata = titre("conditions", "/conditions")

export default function Page() {
  return <PageLegale doc="conditions" />
}
