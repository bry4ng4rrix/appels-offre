import { Panneau } from "@/components/app/coque"
import { EnTetePage } from "@/components/app/page"

export default function PageHorsLigne() {
  return (
    <Panneau>
      <EnTetePage titre="Hors ligne">
        Vous êtes actuellement hors ligne. Reconnectez-vous pour consulter les dernières offres.
      </EnTetePage>
    </Panneau>
  )
}
