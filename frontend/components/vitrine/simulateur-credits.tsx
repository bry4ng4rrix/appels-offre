"use client"

import { AnimatePresence, motion } from "motion/react"
import { CalendarClockIcon, RotateCcwIcon, WalletIcon } from "lucide-react"
import { useState } from "react"

import { NombreAnime } from "@/components/app/nombre-anime"
import { IconeSecteur } from "@/components/offres/icone-secteur"
import { f, type Dico } from "@/lib/i18n"

type Mode = "jour" | "lot"
export type Formule = { plan: string; n: number }
type Offre = { titre: string; secteur: string; libelle: string }

/** Demonstration du decompte des credits, entierement dans le navigateur : aucun appel, aucun vrai solde.
 *  Regles reprises du serveur (Consultation.debiter) : 1 credit par annonce ouverte, gratuit si deja
 *  ouverte le jour meme ; les credits du jour reviennent chaque jour, un lot ne se recharge pas. */
export function SimulateurCredits({
  t,
  exemple,
  offres,
  formules,
}: {
  t: Dico["vitrine"]["tarifs"]["sim"]
  exemple: string
  offres: Offre[]
  formules: Partial<Record<Mode, Formule>>
}) {
  const modes = (["jour", "lot"] as const).filter((m) => formules[m])
  const [mode, setMode] = useState<Mode>(modes[0])
  const quota = formules[mode]!.n
  const [solde, setSolde] = useState(quota)
  const [ouvertes, setOuvertes] = useState<number[]>([])
  const [jour, setJour] = useState(1)
  const [message, setMessage] = useState<string | null>(null)
  const [debits, setDebits] = useState(0)

  function choisir(m: Mode) {
    setMode(m)
    setSolde(formules[m]!.n)
    setOuvertes([])
    setJour(1)
    setMessage(null)
  }
  function consulter(i: number) {
    if (ouvertes.includes(i)) return setMessage(t.deja)
    if (!solde) return setMessage(t.vide)
    setSolde(solde - 1)
    setOuvertes([...ouvertes, i])
    setDebits(debits + 1)
    setMessage(t.ouverte)
  }
  function lendemain() {
    setJour(jour + 1)
    setOuvertes([])
    if (mode === "jour") {
      setSolde(quota)
      setMessage(f(t.recharge, { n: quota }))
    } else setMessage(t.garde)
  }

  return (
    <section aria-label={t.aria} className="min-w-0 overflow-hidden rounded-[22px] bg-popover text-popover-foreground shadow-[0_24px_60px_-36px_var(--ombre)] ring-1 ring-border">
      <div className="flex items-center gap-2 border-b px-4 py-2.5">
        <span className="flex shrink-0 gap-1.5" aria-hidden>
          <span className="size-2.5 rounded-full bg-urgent/50" />
          <span className="size-2.5 rounded-full bg-ambre/60" />
          <span className="size-2.5 rounded-full bg-lointaine/50" />
        </span>
        <span className="ms-1.5 flex min-w-0 items-center gap-1.5 text-xs text-muted-foreground">
          <WalletIcon className="size-3.5 shrink-0" aria-hidden />
          <span className="truncate">{t.titre}</span>
        </span>
        <span className="ms-auto shrink-0 rounded-full bg-ambre/20 px-2 py-0.5 text-xs">{exemple}</span>
      </div>

      <div className="grid gap-5 p-4 sm:p-5">
        {modes.length > 1 && (
          <div className="grid grid-cols-2 gap-1 rounded-full bg-muted p-1">
            {modes.map((m) => (
              <button
                key={m}
                type="button"
                aria-pressed={mode === m}
                onClick={() => choisir(m)}
                className={`min-h-9 rounded-full px-3 py-1.5 text-xs leading-tight font-medium transition-colors sm:text-sm ${
                  mode === m ? "bg-popover text-foreground shadow-sm ring-1 ring-border" : "text-muted-foreground hover:text-foreground"
                }`}
              >
                {f(m === "jour" ? t.modeJour : t.modeLot, { plan: formules[m]!.plan, n: formules[m]!.n })}
              </button>
            ))}
          </div>
        )}

        <div className="flex items-end justify-between gap-4">
          <div className="relative">
            <p className="font-chiffres text-5xl leading-none font-light">
              <NombreAnime valeur={solde} duree={0.5} />
            </p>
            <p className="mt-1.5 text-sm text-muted-foreground">{t.credits}</p>
            <AnimatePresence>
              {debits > 0 && (
                <motion.span
                  key={debits}
                  aria-hidden
                  initial={{ opacity: 1, y: 0 }}
                  animate={{ opacity: 0, y: -28 }}
                  transition={{ duration: 1.1, ease: "easeOut" }}
                  className="absolute -top-1 start-full ms-2 rounded-full bg-urgent/15 px-2 py-0.5 text-xs font-medium whitespace-nowrap text-urgent"
                >
                  {t.debit}
                </motion.span>
              )}
            </AnimatePresence>
          </div>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-muted px-3 py-1 text-xs text-muted-foreground">
            <CalendarClockIcon className="size-3.5" aria-hidden />
            {f(t.jour, { n: jour })}
          </span>
        </div>
        <div className="h-1.5 overflow-hidden rounded-full bg-muted" aria-hidden>
          <div
            className="h-full rounded-full bg-ambre transition-transform duration-500 ease-out ltr:origin-left rtl:origin-right"
            style={{ transform: `scaleX(${quota ? solde / quota : 0})` }}
          />
        </div>

        <ul className="grid gap-2">
          {offres.map((o, i) => {
            const ouverte = ouvertes.includes(i)
            return (
              <li key={o.titre} className="flex min-w-0 flex-wrap items-center gap-3 rounded-2xl bg-muted/60 p-2.5 ps-3">
                <span className="grid size-8 shrink-0 place-items-center rounded-full bg-popover text-lointaine ring-1 ring-border">
                  <IconeSecteur code={o.secteur} className="size-4" />
                </span>
                <span className="min-w-0 flex-1">
                  <span className="block truncate text-sm">{o.titre}</span>
                  <span className="block truncate text-xs text-muted-foreground">{o.libelle}</span>
                </span>
                <button
                  type="button"
                  onClick={() => consulter(i)}
                  className={`inline-flex min-h-9 shrink-0 items-center gap-2 rounded-full px-3.5 text-xs font-medium transition-[background-color,color,scale] active:scale-95 ${
                    ouverte ? "bg-lointaine/15 text-lointaine hover:bg-lointaine/25" : "bg-primary text-primary-foreground hover:bg-primary/90"
                  }`}
                >
                  {ouverte ? t.rouvrir : t.consulter}
                  {!ouverte && <span className="rounded-full bg-primary-foreground/15 px-1.5 py-0.5 text-[0.7rem]">{t.cout}</span>}
                </button>
              </li>
            )
          })}
        </ul>

        <p aria-live="polite" className="min-h-5 text-sm text-muted-foreground">
          {message}
        </p>

        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={lendemain}
            className="inline-flex min-h-10 items-center gap-2 rounded-full bg-ambre px-4 text-sm font-medium text-ambre-foreground transition-[background-color,scale] hover:bg-ambre/90 active:scale-95"
          >
            <CalendarClockIcon className="size-4" aria-hidden />
            {t.lendemain}
          </button>
          <button
            type="button"
            onClick={() => choisir(mode)}
            className="inline-flex min-h-10 items-center gap-2 rounded-full px-4 text-sm ring-1 ring-border transition-colors hover:bg-foreground/5"
          >
            <RotateCcwIcon className="size-4" aria-hidden />
            {t.recommencer}
          </button>
        </div>
        <p className="text-xs text-muted-foreground">{t.note}</p>
      </div>
    </section>
  )
}
