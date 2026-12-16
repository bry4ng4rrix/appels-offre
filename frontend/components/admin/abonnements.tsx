"use client"

import { CheckIcon, PencilIcon, PlusIcon, Trash2Icon, XIcon } from "lucide-react"
import { useState, useTransition } from "react"
import { toast } from "sonner"

import { Champ } from "@/components/app/champ"
import { useFormulaire } from "@/components/app/formulaire"
import { useDico } from "@/components/app/traductions"
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog"
import { Button } from "@/components/ui/button"
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Spinner } from "@/components/ui/spinner"
import { Switch } from "@/components/ui/switch"
import { deciderAbonnement, enregistrerPlan, supprimerPlan } from "@/lib/actions/admin"
import type { Plan } from "@/lib/api/types"
import { f } from "@/lib/i18n"

export function DeciderDemande({ id }: { id: number }) {
  const tx = useDico()
  const [enCours, demarrer] = useTransition()
  const [action, setAction] = useState<"valider" | "refuser" | null>(null)
  const agir = (a: "valider" | "refuser") => {
    setAction(a)
    demarrer(async () => {
      const r = await deciderAbonnement(id, a)
      if (r.ok) toast.success(r.message ?? (a === "valider" ? tx.adminAbo.valide : tx.adminAbo.refusee))
      else toast.error(r.erreur)
    })
  }
  return (
    <div className="flex gap-2">
      <Button variant="secondary" disabled={enCours} onClick={() => agir("refuser")}>
        {enCours && action === "refuser" ? <Spinner /> : <XIcon />} {tx.adminAbo.refuser}
      </Button>
      <Button disabled={enCours} onClick={() => agir("valider")}>
        {enCours && action === "valider" ? <Spinner /> : <CheckIcon />} {tx.adminAbo.valider}
      </Button>
    </div>
  )
}

/** Creer ou modifier un plan. Les regles (emails >= 1...) sont celles du serveur. */
export function DialoguePlan({ plan }: { plan?: Plan }) {
  const tx = useDico()
  const [ouvert, setOuvert] = useState(false)
  const [parJour, setParJour] = useState(plan?.par_jour ?? false)
  const [actif, setActif] = useState(plan?.actif ?? true)
  const action = async (p: Parameters<typeof enregistrerPlan>[1], f: FormData) => {
    const r = await enregistrerPlan(plan?.id ?? null, p, f)
    if (r.ok) setOuvert(false)
    return r
  }
  const { surEnvoi, enCours, erreurs } = useFormulaire(action)
  return (
    <Dialog open={ouvert} onOpenChange={setOuvert}>
      <DialogTrigger
        render={
          plan ? (
            <Button variant="secondary" size="sm">
              <PencilIcon /> {tx.adminAbo.modifier}
            </Button>
          ) : (
            <Button size="lg">
              <PlusIcon /> {tx.adminAbo.nouveauPlan}
            </Button>
          )
        }
      />
      <DialogContent className="sm:max-w-md">
        <form onSubmit={surEnvoi} className="grid gap-5">
          <DialogHeader>
            <DialogTitle>{plan ? f(tx.adminAbo.modifierPlan, { nom: plan.nom }) : tx.adminAbo.nouveauPlan}</DialogTitle>
            <DialogDescription>{tx.adminAbo.planAide}</DialogDescription>
          </DialogHeader>
          <Champ nom="nom" libelle={tx.adminAbo.nom} erreurs={erreurs}>
            <Input id="nom" name="nom" defaultValue={plan?.nom} required />
          </Champ>
          <div className="grid grid-cols-2 gap-4">
            <Champ nom="prix" libelle={tx.adminAbo.prix} erreurs={erreurs}>
              <Input id="prix" name="prix" type="number" min={0} step="0.01" defaultValue={plan?.prix} required />
            </Champ>
            <Champ nom="emails" libelle={tx.adminAbo.credits} erreurs={erreurs}>
              <Input id="emails" name="emails" type="number" min={1} defaultValue={plan?.emails ?? 10} required disabled={parJour} />
            </Champ>
          </div>
          <div className="flex items-center justify-between rounded-2xl bg-muted p-3.5">
            <Label htmlFor="par_jour">{tx.adminAbo.parJour}</Label>
            <Switch id="par_jour" checked={parJour} onCheckedChange={setParJour} />
            <input type="hidden" name="par_jour" value={parJour ? "on" : ""} />
          </div>
          <Champ nom="duree_jours" libelle={tx.adminAbo.duree} aide={tx.adminAbo.dureeAide} erreurs={erreurs}>
            <Input id="duree_jours" name="duree_jours" type="number" min={1} defaultValue={plan?.duree_jours ?? ""} />
          </Champ>
          <div className="flex items-center justify-between rounded-2xl bg-muted p-3.5">
            <Label htmlFor="actif">{tx.adminAbo.propose}</Label>
            <Switch id="actif" checked={actif} onCheckedChange={setActif} />
            <input type="hidden" name="actif" value={actif ? "on" : ""} />
          </div>
          <DialogFooter>
            <Button type="submit" size="lg" disabled={enCours}>
              {enCours && <Spinner />} {tx.commun.enregistrer}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}

/** Supprimer un plan, apres confirmation. Deja utilise, le serveur le retire seulement de l'offre. */
export function SupprimerPlan({ plan }: { plan: Plan }) {
  const tx = useDico()
  const [enCours, demarrer] = useTransition()
  return (
    <AlertDialog>
      <AlertDialogTrigger
        render={
          <Button variant="destructive" size="sm" disabled={enCours}>
            {enCours ? <Spinner /> : <Trash2Icon />} {tx.adminAbo.supprimer}
          </Button>
        }
      />
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>{f(tx.adminAbo.supprimerTitre, { nom: plan.nom })}</AlertDialogTitle>
          <AlertDialogDescription>{tx.adminAbo.supprimerTexte}</AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter>
          <AlertDialogCancel>{tx.commun.annuler}</AlertDialogCancel>
          <AlertDialogAction
            variant="destructive"
            onClick={() =>
              demarrer(async () => {
                const r = await supprimerPlan(plan.id)
                if (r.ok) toast.success(r.message)
                else toast.error(r.erreur)
              })
            }
          >
            {tx.adminAbo.supprimer}
          </AlertDialogAction>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  )
}
