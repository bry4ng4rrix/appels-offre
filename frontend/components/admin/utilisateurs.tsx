"use client"

import { BanIcon, RotateCcwIcon, Trash2Icon } from "lucide-react"
import { useTransition } from "react"
import { toast } from "sonner"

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
import { Spinner } from "@/components/ui/spinner"
import { supprimerUtilisateur, suspendreUtilisateur } from "@/lib/actions/admin"
import { f } from "@/lib/i18n"

/** Suspendre (ou reactiver) et supprimer un compte. La suppression demande confirmation. */
export function ActionsUtilisateur({ id, email, actif }: { id: number; email: string; actif: boolean }) {
  const tx = useDico()
  const a = tx.adminUtilisateurs
  const [enCours, demarrer] = useTransition()
  const agir = (appel: () => ReturnType<typeof supprimerUtilisateur>) =>
    demarrer(async () => {
      const r = await appel()
      if (r.ok) toast.success(r.message)
      else toast.error(r.erreur)
    })
  return (
    <div className="flex gap-2">
      <Button variant="secondary" size="sm" disabled={enCours} onClick={() => agir(() => suspendreUtilisateur(id))}>
        {enCours ? <Spinner /> : actif ? <BanIcon /> : <RotateCcwIcon />} {actif ? a.suspendre : a.reactiver}
      </Button>
      <AlertDialog>
        <AlertDialogTrigger
          render={
            <Button variant="destructive" size="sm" disabled={enCours}>
              <Trash2Icon /> {a.supprimer}
            </Button>
          }
        />
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>{f(a.confirmerTitre, { email })}</AlertDialogTitle>
            <AlertDialogDescription>{a.confirmerTexte}</AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>{tx.commun.annuler}</AlertDialogCancel>
            <AlertDialogAction variant="destructive" onClick={() => agir(() => supprimerUtilisateur(id))}>
              {a.supprimer}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  )
}
