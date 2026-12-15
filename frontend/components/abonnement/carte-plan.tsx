import { CheckIcon, InfoIcon } from "lucide-react"

import type { Plan } from "@/lib/api/types"
import { formateurs } from "@/lib/format"
import { f } from "@/lib/i18n"
import { dico } from "@/lib/i18n/serveur"
import { cn } from "@/lib/utils"

type DicoPlan = Awaited<ReturnType<typeof dico>>["plan"]

/** « 1 an », « 1 mois » (30 jours = un mois calendaire, cote serveur) ou « N jours ». */
export function dureePlan(jours: number, p: DicoPlan) {
  return jours === 365 ? p.unAn : jours === 30 ? p.unMois : f(p.nJours, { j: jours })
}

/** Les lignes « inclus » d'un plan, en emails d'alertes. */
export function lignesPlan(plan: Plan, p: DicoPlan, dollar: (n: number) => string) {
  const total = plan.duree_jours === 30 ? p.totalMois : plan.duree_jours ? f(p.total, { n: plan.duree_jours }) : null
  return plan.par_jour
    ? [p.parJour, plan.duree_jours ? f(p.pendant, { j: dureePlan(plan.duree_jours, p) }) : p.sansLimite, ...(total ? [total] : []), f(p.prixEmail, { prix: dollar(plan.prix_email) })]
    : [f(p.enReserve, { n: plan.emails }), p.sansLimite, f(p.prixEmail, { prix: dollar(plan.prix_email) })]
}

/** Un plan en carte de tarif. Le texte vient des champs du plan (administration).
 *  Les classes pr-* n'animent qu'a l'interieur d'une Scene (accueil) ; ailleurs, la carte est fixe. */
export async function CartePlan({
  plan,
  vedette,
  action,
  photo,
  className,
  style,
}: {
  plan: Plan
  vedette?: boolean
  action: React.ReactNode
  /** Bandeau photo en haut de la carte (page d'accueil seulement) */
  photo?: string
  className?: string
  style?: React.CSSProperties
}) {
  const d = await dico()
  const { dollar } = formateurs(d.locale)
  const p = d.plan
  const inclus = lignesPlan(plan, p, dollar)
  return (
    <div
      style={style}
      className={cn(
        "relative isolate flex flex-col overflow-hidden rounded-[24px] verre-carte p-6 transition-[translate,box-shadow] duration-300 ease-out hover:-translate-y-1",
        // Lumiere en haut de la carte, plus chaude sur la formule mise en avant.
        "before:pointer-events-none before:absolute before:inset-x-0 before:top-0 before:-z-10 before:h-40 before:bg-linear-to-b before:from-foreground/[0.07] before:to-transparent",
        vedette
          ? "shadow-[0_24px_60px_-26px_color-mix(in_oklab,var(--ambre)_70%,transparent)] ring-2 ring-ambre/60 before:from-ambre/20 hover:shadow-[0_30px_70px_-26px_color-mix(in_oklab,var(--ambre)_85%,transparent)]"
          : "hover:shadow-[0_28px_60px_-30px_var(--ombre)] hover:ring-1 hover:ring-ambre/30",
        className,
      )}
    >
      {photo && (
        // eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien
        <img src={photo} alt="" loading="lazy" className="-mx-6 -mt-6 mb-5 h-32 max-w-none object-cover" style={{ width: "calc(100% + 3rem)" }} />
      )}
      <div className="flex items-center justify-between gap-3">
        <h3 className="text-lg font-medium">{plan.nom}</h3>
        {vedette && <span className="rounded-full bg-ambre px-2.5 py-0.5 text-xs font-medium text-ambre-foreground">{p.recommande}</span>}
      </div>
      <p className="mt-1 text-sm text-muted-foreground">
        {plan.par_jour
          ? plan.duree_jours ? f(p.descJourDuree, { j: dureePlan(plan.duree_jours, p) }) : p.descJour
          : p.descLot}
      </p>
      <p className="mt-6 flex items-baseline gap-2">
        <span className="font-chiffres text-5xl leading-none font-light">{dollar(plan.prix)}</span>
        <span className="text-sm text-muted-foreground">{plan.par_jour && plan.duree_jours ? f(p.parDuree, { j: dureePlan(plan.duree_jours, p) }) : p.uneFois}</span>
      </p>
      <div className="mt-6">{action}</div>
      <ul className="mt-6 grid gap-2.5 text-sm" aria-label={p.inclus}>
        {inclus.map((l, i) => (
          <li key={l} className="pr-glisse flex gap-2.5" style={{ "--d": `${0.5 + i * 0.08}s` } as React.CSSProperties}>
            <span className={cn("grid size-5 shrink-0 place-items-center rounded-full", vedette ? "bg-ambre text-ambre-foreground" : "bg-marque/15 text-marque")}>
              <CheckIcon className="size-3" aria-hidden />
            </span>
            {l}
          </li>
        ))}
      </ul>
      {plan.par_jour && (
        <p className="mt-auto flex gap-2 pt-5 text-xs text-muted-foreground">
          <InfoIcon className="mt-px size-3.5 shrink-0" aria-hidden />
          {p.nonReportes}
        </p>
      )}
    </div>
  )
}
