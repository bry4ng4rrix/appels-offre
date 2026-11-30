"use client"

import { useTransition } from "react"
import { toast } from "sonner"

import { useDico } from "@/components/app/traductions"
import { Button } from "@/components/ui/button"
import { Spinner } from "@/components/ui/spinner"
import { demanderPlan } from "@/lib/actions/compte"

/** Demande validee a la main par un admin (paiement hors ligne). `discret` : sous le bouton « Payer ». */
export function DemanderPlan({ plan, vedette, discret }: { plan: number; vedette?: boolean; discret?: boolean }) {
  const d = useDico()
  const [enCours, demarrer] = useTransition()
  return (
    <Button
      size={discret ? "sm" : "lg"}
      variant={discret ? "ghost" : vedette ? "default" : "outline"}
      className={discret ? "w-full text-muted-foreground" : "h-11 w-full"}
      disabled={enCours}
      onClick={() =>
        demarrer(async () => {
          const r = await demanderPlan(plan)
          if (r.ok) toast.success(r.message ?? d.plan.demandeEnvoyee)
          else toast.error(r.erreur)
        })
      }
    >
      {enCours && <Spinner />} {discret ? d.plan.autreMoyen : d.plan.demander}
    </Button>
  )
}
