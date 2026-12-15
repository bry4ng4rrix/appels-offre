"use client"

import { WalletIcon } from "lucide-react"
import { useTransition } from "react"
import { toast } from "sonner"

import { useDico } from "@/components/app/traductions"
import { Button } from "@/components/ui/button"
import { Spinner } from "@/components/ui/spinner"
import { payerPlan } from "@/lib/actions/compte"
import { formateurs } from "@/lib/format"
import { f } from "@/lib/i18n"

/** Paiement en ligne (Papi.mg) : cree le lien de paiement puis quitte le site pour la page de Papi.
 *  L'abonnement est active des que Papi confirme le paiement (services/papi.py). */
export function PayerPlan({ plan, montant, vedette }: { plan: number; montant: number; vedette?: boolean }) {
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
