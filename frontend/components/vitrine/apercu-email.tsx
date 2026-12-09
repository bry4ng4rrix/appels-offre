import { MailIcon } from "lucide-react"

import { IconeSecteur } from "@/components/offres/icone-secteur"

const LIGNES = [
  { secteur: "construction", score: 92, jours: 3, titre: "w-4/5" },
  { secteur: "education", score: 87, jours: 5, titre: "w-3/5" },
  { secteur: "energie", score: 81, jours: 6, titre: "w-2/3" },
]

/** Le recapitulatif du jour tel qu'il arrive dans la boite mail (titres d'offres schematises). */
export function ApercuEmail({ libelle, sujet, prefixe }: { libelle: string; sujet: string; prefixe: string }) {
  return (
    <div role="img" aria-label={libelle} className="rounded-[22px] bg-background/60 p-4 ring-1 ring-border sm:p-5">
      <div className="flex items-center gap-3">
        <span className="grid size-9 shrink-0 place-items-center rounded-full bg-ambre text-ambre-foreground">
          <MailIcon className="size-4" />
        </span>
        <div className="min-w-0 flex-1">
          <p className="flex justify-between text-sm font-medium">
            Label Collectes <span className="font-normal text-muted-foreground tabular-nums">07:00</span>
          </p>
          <p className="truncate text-sm text-muted-foreground">{sujet}</p>
        </div>
      </div>
      <ul className="mt-4 grid gap-2">
        {LIGNES.map((l) => (
          <li key={l.secteur} className="flex items-center gap-3 rounded-2xl verre-carte px-3 py-2.5">
            <span className="grid size-8 shrink-0 place-items-center rounded-xl bg-accent text-accent-foreground">
              <IconeSecteur code={l.secteur} className="size-4" />
            </span>
            <span className="grid min-w-0 flex-1 gap-1.5" aria-hidden>
              <span className={`h-2 rounded-full bg-foreground/45 ${l.titre}`} />
              <span className="h-2 w-2/5 rounded-full bg-foreground/20" />
            </span>
            <span className="rounded-full bg-lointaine/15 px-2 py-0.5 text-xs font-medium text-lointaine tabular-nums">{l.score} %</span>
            <span className="rounded-full bg-urgent/12 px-2 py-0.5 text-xs font-medium text-urgent tabular-nums">
              {prefixe}
              {l.jours}
            </span>
          </li>
        ))}
      </ul>
    </div>
  )
}
