"use client"

import { SparklesIcon } from "lucide-react"
import { useEffect, useState, useTransition } from "react"

import { useDico } from "@/components/app/traductions"
import { Button } from "@/components/ui/button"
import { Spinner } from "@/components/ui/spinner"
import { genererResume, lireResume } from "@/lib/actions/offres"
import type { ResumeIA as Resume } from "@/lib/api/types"
import { f } from "@/lib/i18n"

/** Relecture pendant la generation : toutes les 3 s, 4 minutes au plus. */
const RELECTURE_MS = 3000
const RELECTURES_MAX = 80

/** Resume de l'offre par l'IA, dans la langue de la page (celle du menu des langues).
 *  Deja fait : il s'affiche sans clic. Sinon un bouton le lance ; il se redige sur le VPS. */
export function ResumeIA({ offre, langue }: { offre: string; langue: string }) {
  const d = useDico()
  const t = d.resumeIa
  const [resume, setResume] = useState<Resume | null>(null)
  const [charge, setCharge] = useState(false)
  const [relectures, setRelectures] = useState(0)
  const [erreur, setErreur] = useState<string | null>(null)
  const [envoi, demarrer] = useTransition()

  useEffect(() => {
    let actif = true
    lireResume(offre, langue).then((r) => {
      if (!actif) return
      setResume(r)
      setCharge(true)
    })
    return () => {
      actif = false
    }
  }, [offre, langue])

  useEffect(() => {
    if (resume?.statut !== "en_cours" || relectures >= RELECTURES_MAX) return
    const minuteur = setTimeout(() => {
      lireResume(offre, langue).then((r) => {
        setResume(r)
        setRelectures((n) => n + 1)
      })
    }, RELECTURE_MS)
    return () => clearTimeout(minuteur)
  }, [resume, relectures, offre, langue])

  const lancer = () =>
    demarrer(async () => {
      setErreur(null)
      setRelectures(0)
      const r = await genererResume(offre, langue)
      if (r.ok) setResume(r.resume)
      else setErreur(r.erreur)
    })

  const nomLangue = new Intl.DisplayNames(d.locale, { type: "language" }).of(langue) ?? langue
  const contenu = resume?.statut === "pret" ? resume.contenu : null
  const enCours = resume?.statut === "en_cours" && relectures < RELECTURES_MAX
  const rate = resume?.statut === "echec" || (resume?.statut === "en_cours" && !enCours)

  return (
    <section className="mb-6 rounded-[22px] verre-carte p-5 sm:p-8" aria-labelledby="t-resume-ia" aria-busy={enCours}>
      <h2 id="t-resume-ia" className="flex items-center gap-2 text-sm text-muted-foreground">
        <SparklesIcon className="size-4 text-marque" aria-hidden /> {t.titre}
      </h2>

      {contenu ? (
        <div className="mt-4 grid max-w-[72ch] gap-5 text-[0.97rem] leading-relaxed">
          {contenu.resume && <p>{contenu.resume}</p>}
          {(
            [
              [t.missions, contenu.missions],
              [t.conditions, contenu.conditions],
              [t.pratique, contenu.pratique],
            ] as const
          ).map(
            ([titre, elements]) =>
              elements.length > 0 && (
                <div key={titre}>
                  <h3 className="text-sm font-medium">{titre}</h3>
                  <ul className="mt-1.5 grid list-disc gap-1 ps-5 marker:text-marque">
                    {elements.map((e) => (
                      <li key={e}>{e}</li>
                    ))}
                  </ul>
                </div>
              ),
          )}
          <p className="text-xs text-muted-foreground">{t.avertissement}</p>
        </div>
      ) : enCours ? (
        <p className="mt-4 flex items-center gap-2.5 text-sm text-muted-foreground" role="status">
          <Spinner /> {t.enCours}
        </p>
      ) : (
        <div className="mt-3 grid justify-items-start gap-3">
          <p className="max-w-[60ch] text-sm text-muted-foreground">{rate ? t.echec : t.texte}</p>
          {erreur && <p className="text-sm text-destructive">{erreur}</p>}
          <Button onClick={lancer} disabled={envoi || !charge} className="max-sm:w-full">
            {envoi ? <Spinner /> : <SparklesIcon />} {rate ? t.reessayer : f(t.bouton, { langue: nomLangue })}
          </Button>
        </div>
      )}
    </section>
  )
}
