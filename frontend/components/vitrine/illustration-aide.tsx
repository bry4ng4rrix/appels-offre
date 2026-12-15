import { BellIcon, BookOpenIcon, TicketIcon } from "lucide-react"

import { MarqueAO } from "@/components/app/marque"

import { Scene } from "@/components/vitrine/scene"
import type { Dico } from "@/lib/i18n"

const apres = (s: number) => ({ "--d": `${s}s` }) as React.CSSProperties

/** Centre d'aide schematise a cote de la FAQ : une vraie question de la FAQ et sa reponse arrivent
 *  (pr-*, une fois), des fiches flottent autour (eq-carte). Decoratif : le texte est dans la FAQ. */
export function IllustrationAide({ t, question }: { t: Dico["vitrine"]["faq"]; question: string }) {
  return (
    <Scene aria-hidden className="relative isolate mx-auto mt-6 w-full max-w-[22rem] px-4 pt-10 pb-14">
      <span className="halo halo-derive top-1/2 left-1/2 size-[20rem] -translate-x-1/2 -translate-y-1/2 [--halo:color-mix(in_oklab,var(--ambre)_24%,transparent)]" />

      <div className="pr-monte rounded-[22px] bg-popover text-popover-foreground shadow-[0_24px_60px_-34px_var(--ombre)] ring-1 ring-border" style={apres(0.1)}>
        <div className="flex items-center gap-3 border-b px-4 py-3">
          <MarqueAO className="size-9 text-[0.8rem]" pastille="ring-popover" />
          <div className="min-w-0">
            <p className="truncate text-sm font-medium">{t.aide}</p>
            <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <span className="battement size-1.5 rounded-full bg-lointaine" />
              {t.enLigne}
            </p>
          </div>
        </div>
        <div className="grid gap-3 p-4">
          <div className="pr-arrive ms-6 flex items-end justify-end gap-2" style={apres(0.5)}>
            <p className="rounded-2xl rounded-ee-md bg-ambre/20 px-3.5 py-2.5 text-sm">{question}</p>
            {/* eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien */}
            <img src="/images/avatars/comptabilite.webp" alt="" className="size-6 shrink-0 rounded-full object-cover" />
          </div>
          <div className="pr-arrive me-4 flex items-end gap-2" style={apres(1.3)}>
            <MarqueAO className="size-6 text-[0.55rem]" pastille="ring-popover" />
            <p className="rounded-2xl rounded-es-md bg-muted px-3.5 py-2.5 text-sm">{t.bulleR}</p>
          </div>
          <div className="pr-fond flex gap-1.5 ps-1" style={apres(1.9)}>
            {[0, 1, 2].map((i) => (
              <span key={i} className="eq-carte size-1.5 rounded-full bg-muted-foreground/50" style={apres(i * 0.25)} />
            ))}
          </div>
        </div>
      </div>

      {[
        { icone: BookOpenIcon, texte: t.categories.general, place: "end-0 top-0", d: 1.6 },
        { icone: TicketIcon, texte: t.categories.credits, place: "end-2 bottom-0", d: 2 },
        { icone: BellIcon, texte: t.categories.compte, place: "start-0 bottom-6 max-sm:hidden", d: 2.4 },
      ].map(({ icone: Icone, texte, place, d }) => (
        <div key={texte} className={`pr-pop absolute ${place}`} style={apres(d)}>
          <div className="eq-carte flex items-center gap-2 rounded-2xl bg-popover px-3 py-2 text-xs shadow-[0_14px_30px_-18px_var(--ombre)] ring-1 ring-border" style={apres(d)}>
            <Icone className="size-3.5 text-lointaine" />
            <span className="whitespace-nowrap">{texte}</span>
          </div>
        </div>
      ))}
    </Scene>
  )
}
