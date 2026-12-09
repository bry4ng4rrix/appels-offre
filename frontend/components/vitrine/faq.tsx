"use client"

import { Accordion } from "@base-ui/react/accordion"
import { ChevronDownIcon, SearchIcon, SearchXIcon, XIcon } from "lucide-react"
import { useId, useState } from "react"

import { f, type Dico } from "@/lib/i18n"

export type Categorie = keyof Dico["vitrine"]["faq"]["categories"]
export type Question = { q: string; r: string; cat: Categorie }
type Textes = Pick<Dico["vitrine"]["faq"], "recherche" | "effacer" | "toutes" | "aucune" | "resultats" | "categories">

/** « Equipe » trouve « équipe » : comparaison sans accents ni majuscules. */
const simple = (s: string) => s.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase()

/** FAQ de l'accueil : recherche instantanee et categories, cote navigateur, sur les questions recues.
 *  Les reponses fermees restent dans la page (hiddenUntilFound) : Ctrl+F et moteurs les trouvent. */
export function Faq({ questions, t }: { questions: Question[]; t: Textes }) {
  const [categorie, setCategorie] = useState<Categorie | null>(null)
  const [recherche, setRecherche] = useState("")
  const champ = useId()
  const terme = simple(recherche.trim())
  const visibles = questions.filter((x) => (!categorie || x.cat === categorie) && (!terme || simple(`${x.q} ${x.r}`).includes(terme)))
  const categories = Object.entries(t.categories) as [Categorie, string][]

  return (
    <div className="grid min-w-0 content-start gap-4">
      <div className="relative">
        <label htmlFor={champ} className="sr-only">
          {t.recherche}
        </label>
        <SearchIcon className="pointer-events-none absolute start-4 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" aria-hidden />
        <input
          id={champ}
          type="search"
          value={recherche}
          onChange={(e) => setRecherche(e.target.value)}
          placeholder={t.recherche}
          className="h-12 w-full rounded-full bg-popover ps-11 pe-12 text-base ring-1 ring-border transition-shadow outline-none placeholder:text-muted-foreground focus-visible:ring-2 focus-visible:ring-ambre/70 [&::-webkit-search-cancel-button]:hidden"
        />
        {recherche && (
          <button
            type="button"
            onClick={() => setRecherche("")}
            aria-label={t.effacer}
            className="absolute end-1.5 top-1/2 grid size-9 -translate-y-1/2 place-items-center rounded-full text-muted-foreground transition-colors hover:bg-foreground/10 hover:text-foreground"
          >
            <XIcon className="size-4" />
          </button>
        )}
      </div>

      <div className="flex flex-wrap gap-2">
        {[[null, t.toutes] as const, ...categories].map(([cle, nom]) => {
          const actif = categorie === cle
          const n = questions.filter((x) => !cle || x.cat === cle).length
          return (
            <button
              key={nom}
              type="button"
              aria-pressed={actif}
              onClick={() => setCategorie(cle)}
              className={`inline-flex min-h-9 items-center gap-2 rounded-full px-3.5 text-sm transition-colors ${
                actif ? "bg-ambre font-medium text-ambre-foreground" : "bg-popover ring-1 ring-border hover:bg-foreground/5"
              }`}
            >
              {nom}
              <span className={`text-xs tabular-nums ${actif ? "opacity-70" : "text-muted-foreground"}`}>{n}</span>
            </button>
          )
        })}
      </div>

      <p className="sr-only" aria-live="polite">
        {f(t.resultats, { n: visibles.length })}
      </p>

      {visibles.length ? (
        <Accordion.Root defaultValue={[questions[0].q]} className="grid gap-2.5">
          {visibles.map((x) => (
            <Accordion.Item
              key={x.q}
              value={x.q}
              className="group/q rounded-[22px] verre-carte transition-[background-color,box-shadow] duration-300 hover:bg-foreground/[0.04] data-open:bg-ambre/[0.07] data-open:shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--ambre)_45%,transparent)]"
            >
              <Accordion.Header>
                <Accordion.Trigger className="flex w-full items-center gap-4 rounded-[22px] px-5 py-4 text-start text-base outline-none focus-visible:ring-3 focus-visible:ring-ring/50">
                  <span className="flex-1">{x.q}</span>
                  <span className="grid size-8 shrink-0 place-items-center rounded-full bg-foreground/[0.06] transition-[rotate,background-color,color] duration-300 group-data-open/q:rotate-180 group-data-open/q:bg-ambre group-data-open/q:text-ambre-foreground">
                    <ChevronDownIcon className="size-4" aria-hidden />
                  </span>
                </Accordion.Trigger>
              </Accordion.Header>
              <Accordion.Panel
                hiddenUntilFound
                className="h-(--accordion-panel-height) overflow-hidden transition-[height,opacity] duration-300 ease-out data-ending-style:h-0 data-ending-style:opacity-0 data-starting-style:h-0 data-starting-style:opacity-0"
              >
                <p className="px-5 pb-5 text-sm leading-relaxed text-muted-foreground">{x.r}</p>
              </Accordion.Panel>
            </Accordion.Item>
          ))}
        </Accordion.Root>
      ) : (
        <div className="grid justify-items-center gap-3 rounded-[22px] verre-carte px-5 py-10 text-center">
          <SearchXIcon className="size-6 text-muted-foreground" aria-hidden />
          <p className="text-sm text-muted-foreground">{f(t.aucune, { q: recherche.trim() })}</p>
          <button
            type="button"
            onClick={() => {
              setRecherche("")
              setCategorie(null)
            }}
            className="rounded-full px-4 py-2 text-sm font-medium ring-1 ring-border transition-colors hover:bg-foreground/5"
          >
            {t.effacer}
          </button>
        </div>
      )}
    </div>
  )
}
