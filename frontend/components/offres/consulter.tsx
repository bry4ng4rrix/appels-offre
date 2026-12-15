"use client"

import { AnimatePresence, motion } from "motion/react"
import { ExternalLinkIcon, SparklesIcon } from "lucide-react"
import { useState, useTransition } from "react"
import { toast } from "sonner"

import { useDico } from "@/components/app/traductions"
import { Button } from "@/components/ui/button"
import { Spinner } from "@/components/ui/spinner"
import { consulter } from "@/lib/actions/offres"

type Props = { id: string; lienAdmin?: string | null; aUnLien: boolean }

/** Ouvre l'annonce officielle (libre) ; le serveur note l'ouverture pour le rappel « ferme bientot ». */
export function Consulter({ id, lienAdmin, aUnLien }: Props) {
  const d = useDico()
  const [lien, setLien] = useState<string | null>(lienAdmin ?? null)
  const [enCours, demarrer] = useTransition()

  if (!aUnLien)
    return <p className="text-sm text-muted-foreground">{d.consulter.sansLien}</p>

  function ouvrir() {
    // Onglet ouvert pendant le clic : apres l'appel, le navigateur le bloquerait.
    const onglet = window.open("", "_blank")
    demarrer(async () => {
      const r = await consulter(id)
      if (r.ok) {
        setLien(r.lien)
        if (onglet) {
          onglet.opener = null
          onglet.location.href = r.lien
        }
      } else {
        onglet?.close()
        toast.error(r.erreur)
      }
    })
  }

  return (
    <div className="grid gap-3">
      <AnimatePresence mode="wait" initial={false}>
        {lien ? (
          <motion.div
            key="lien"
            initial={{ opacity: 0, y: 8, scale: 0.98 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            transition={{ type: "spring", stiffness: 380, damping: 30 }}
          >
            <Button nativeButton={false} size="lg" className="h-auto min-h-12 w-full py-2.5 text-base whitespace-normal" render={<a href={lien} target="_blank" rel="noopener noreferrer" />}>
              <ExternalLinkIcon /> {d.consulter.ouvrir}
            </Button>
          </motion.div>
        ) : (
          <motion.div key="bouton" exit={{ opacity: 0, y: -6 }}>
            <Button size="lg" className="h-auto min-h-12 w-full py-2.5 text-base whitespace-normal" onClick={ouvrir} disabled={enCours}>
              {enCours ? <Spinner /> : <SparklesIcon />} {d.consulter.consulter}
            </Button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
