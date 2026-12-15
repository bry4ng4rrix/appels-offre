"use client"

import { WalletIcon } from "lucide-react"
import { useTransition } from "react"
import { toast } from "sonner"

import { useDico } from "@/components/app/traductions"
import { Button } from "@/components/ui/button"
import { Spinner } from "@/components/ui/spinner"
import { demanderPlan, payerPlan } from "@/lib/actions/compte"
import { formateurs } from "@/lib/format"
import { f } from "@/lib/i18n"

/** Paiement en ligne (Papi.mg) : cree le lien de paiement puis quitte le site pour la page de Papi.
 *  Papi inactif (cles absentes) : envoie une demande validee a la main par un admin. */
export function PayerPlan({ plan, montant, vedette, enLigne }: { plan: number; montant: number; vedette?: boolean; enLigne: boolean }) {
  const d = useDico()
  const { ariary } = formateurs(d.locale)
  const [enCours, demarrer] = useTransition()
  return (
    <Button
      size="lg"
      variant={vedette ? "default" : "outline"}
      className="h-11 w-full"
      disabled={enCours}
      onClick={() =>
        demarrer(async () => {
          if (!enLigne) {
            const r = await demanderPlan(plan)
            if (r.ok) toast.success(r.message ?? d.plan.demandeEnvoyee)
            else toast.error(r.erreur)
            return
          }
          const r = await payerPlan(plan)
          if (r.ok && r.donnees) window.location.assign(r.donnees.lien)
          else if (!r.ok) toast.error(r.erreur)
        })
      }
    >
      {enCours ? <Spinner /> : <WalletIcon />} {f(d.plan.payer, { montant: ariary(montant) })}
    </Button>
  )
}
