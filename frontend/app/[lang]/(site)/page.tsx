import { BookOpenCheckIcon, CheckIcon, CircleCheckIcon, FlagIcon, GlobeIcon, LayersIcon, RotateCcwIcon, SparklesIcon } from "lucide-react"
import type { Metadata } from "next"
import { Suspense } from "react"

import { CartePlan } from "@/components/abonnement/carte-plan"
import { BoutonLien } from "@/components/app/bouton-lien"
import { Panneau } from "@/components/app/coque"
import { NombreAnime } from "@/components/app/nombre-anime"
import { GrilleOffres } from "@/components/offres/carte-offre"
import { ApercuEmail } from "@/components/vitrine/apercu-email"
import { CarteHero } from "@/components/vitrine/carte-hero"
import { IllustrationRappel } from "@/components/vitrine/illustration-rappel"
import { Fond } from "@/components/vitrine/fond"
import { SectionPromo } from "@/components/vitrine/promo"
import { ScenesSecteurs } from "@/components/vitrine/scenes-secteurs"
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion"
import { Skeleton } from "@/components/ui/skeleton"
import { formateurs } from "@/lib/format"
import { f } from "@/lib/i18n"
import { dico } from "@/lib/i18n/serveur"
import { pointsPublics, vitrine } from "@/lib/public"
import { moiOuRien, plans } from "@/lib/session"

export async function generateMetadata(): Promise<Metadata> {
  return { title: { absolute: (await dico()).titres.accueilComplet } }
}

export default function Accueil() {
  return (
    <div className="relative isolate grid gap-4">
      {/* Halos derriere les panneaux de verre : la lumiere passe d'une section a l'autre. */}
      <div aria-hidden className="pointer-events-none absolute inset-0 -z-10 overflow-clip">
        <span className="halo top-[4%] -left-[12%] size-[26rem] sm:size-[44rem] [--halo:color-mix(in_oklab,var(--ambre)_22%,transparent)]" />
        <span className="halo top-[22%] -right-[14%] size-[28rem] sm:size-[48rem]" />
        <span className="halo top-[46%] -left-[16%] size-[28rem] sm:size-[46rem]" />
        <span className="halo top-[68%] -right-[12%] size-[26rem] sm:size-[44rem] [--halo:color-mix(in_oklab,var(--ambre)_18%,transparent)]" />
        <span className="halo top-[88%] left-[20%] size-[24rem] sm:size-[40rem]" />
      </div>
      <Suspense fallback={<Skeleton className="h-[34rem] w-full rounded-[30px]" />}>
        <Hero />
      </Suspense>
      <Suspense fallback={<Skeleton className="h-[24rem] w-full rounded-[30px]" />}>
        <Secteurs />
      </Suspense>
      <Suspense fallback={null}>
        <Avantages />
      </Suspense>
      <Suspense fallback={null}>
        <Promo />
      </Suspense>
      <Suspense fallback={<Skeleton className="h-[40rem] w-full rounded-[30px]" />}>
        <Urgentes />
      </Suspense>
      <Suspense fallback={null}>
        <Questions />
      </Suspense>
      <Suspense fallback={null}>
        <Credits />
      </Suspense>
      <Suspense fallback={null}>
        <Appel />
      </Suspense>
    </div>
  )
}

function Tuile({ icone, libelle, valeur }: { icone: React.ReactNode; libelle: string; valeur: React.ReactNode }) {
  return (
    <div className="flex min-w-0 flex-col justify-between gap-1 rounded-2xl verre-carte px-3 py-3 sm:px-4">
      <p className="flex items-start gap-1.5 text-xs leading-tight text-muted-foreground [&>svg]:mt-px [&>svg]:shrink-0">
        {icone}
        {libelle}
      </p>
      <p className="text-2xl font-light tabular-nums">{valeur}</p>
    </div>
  )
}

async function Boutons() {
  const [m, d] = await Promise.all([moiOuRien(), dico()])
  if (m)
    return (
      <BoutonLien href={m.admin ? "/offres" : "/pour-vous"} size="lg" className="h-12 px-6 text-base">
        <SparklesIcon /> {m.admin ? d.vitrine.voirOffres : d.vitrine.voirSuggestions}
      </BoutonLien>
    )
  return (
    <>
      <BoutonLien href="/inscription" size="lg" className="h-12 px-6 text-base">
        {d.vitrine.creerGratuit}
      </BoutonLien>
      <BoutonLien href="/connexion" variant="secondary" size="lg" className="h-12 px-6 text-base">
        {d.nav.seConnecter}
      </BoutonLien>
    </>
  )
}

async function Hero() {
  const [{ stats, nbSources }, points, d] = await Promise.all([vitrine(), pointsPublics(), dico()])
  const { entier } = formateurs(d.locale)
  return (
    <Panneau className="relative isolate overflow-clip grid items-center gap-8 lg:grid-cols-[1.25fr_1fr] lg:p-10">
      <Fond image="hero" />
      {/* Lumiere derriere le titre */}
      <span className="halo halo-derive -top-[30%] -left-[18%] size-[30rem] sm:size-[46rem] [--halo:color-mix(in_oklab,var(--ambre)_26%,transparent)]" />
      <div>
        <span className="inline-flex items-center gap-2 rounded-full bg-accent px-3 py-1 text-xs text-accent-foreground">
          <span className="size-1.5 rounded-full bg-ambre battement" /> {d.vitrine.collecte}
        </span>
        <h2 className="mt-5 text-4xl leading-[1.1] font-light tracking-tight text-balance sm:text-5xl">
          {d.vitrine.titre}
        </h2>
        <p className="mt-5 max-w-xl leading-relaxed text-muted-foreground">
          {d.vitrine.texte}
        </p>
        <div className="mt-7 grid grid-cols-3 gap-2">
          <Tuile icone={<LayersIcon className="size-3.5" />} libelle={d.vitrine.ouvertes} valeur={<NombreAnime valeur={stats.ouvertes} depuisZero duree={1.2} />} />
          <Tuile icone={<FlagIcon className="size-3.5 text-urgent" />} libelle={d.vitrine.sous7} valeur={<NombreAnime valeur={stats.urgentes} depuisZero duree={1.2} />} />
          <Tuile icone={<GlobeIcon className="size-3.5" />} libelle={d.vitrine.sources} valeur={entier(nbSources)} />
        </div>
        <div className="mt-7 flex flex-wrap gap-2 max-sm:*:grow">
          <Suspense fallback={<Skeleton className="h-12 w-56 rounded-full" />}>
            <Boutons />
          </Suspense>
        </div>
      </div>
      <CarteHero points={points} libelle={d.carteMonde.heroLien} legende={d.carteMonde.heroLegende} />
    </Panneau>
  )
}

async function Urgentes() {
  const [{ urgentes, stats }, d] = await Promise.all([vitrine(), dico()])
  const { entier } = formateurs(d.locale)
  return (
    <Panneau>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="flex items-center gap-2.5 text-xl font-medium sm:text-[1.4rem]">
            <span className="size-2.5 rounded-full bg-urgent" aria-hidden /> {d.vitrine.urgentesTitre}
          </h2>
          <p className="mt-1.5 text-sm text-muted-foreground">
            {f(d.vitrine.urgentesTexte, { n: entier(stats.urgentes) })}
          </p>
        </div>
        <BoutonLien href="/offres?etat=actionnables" variant="secondary" size="lg" className="max-sm:w-full">
          {d.vitrine.toutes}
        </BoutonLien>
      </div>
      <div className="mt-6">
        {urgentes.length ? (
          <GrilleOffres offres={urgentes} />
        ) : (
          <p className="rounded-[22px] bg-card p-10 text-center text-muted-foreground">{d.vitrine.aucuneUrgente}</p>
        )}
      </div>
    </Panneau>
  )
}

/** Un secteur par scene animee, avec ses offres ouvertes. */
async function Secteurs() {
  const [{ stats }, d] = await Promise.all([vitrine(), dico()])
  const { entier } = formateurs(d.locale)
  return (
    <Panneau>
      <h2 className="text-xl font-medium sm:text-[1.4rem]">{d.vitrine.secteursTitre}</h2>
      <p className="mt-1.5 text-sm text-muted-foreground">{d.vitrine.secteursTexte}</p>
      <div className="mt-5">
        <ScenesSecteurs noms={d.vitrine.secteurs} nombre={(code) => f(d.vitrine.nOffres, { n: entier(stats.par_secteur?.[code] ?? 0) })} />
      </div>
    </Panneau>
  )
}

/** Pour les visiteurs : ce qu'un compte gratuit ajoute. */
async function Avantages() {
  const [m, d] = await Promise.all([moiOuRien(), dico()])
  if (m) return null
  const avantages = [d.vitrine.avantage1, d.vitrine.avantage2, d.vitrine.avantage3, d.vitrine.avantage4, d.vitrine.avantage5]
  return (
    <Panneau className="relative isolate overflow-clip grid grid-cols-1 items-center gap-6 lg:grid-cols-[minmax(0,27rem)_1fr] lg:gap-10 xl:grid-cols-[minmax(0,26rem)_1fr_minmax(0,17rem)]">
      <Fond image="deadlines" />
      <ApercuEmail libelle={d.vitrine.emailExemple} sujet={d.vitrine.emailSujet} prefixe={d.echeance.prefixe} />
      <div>
        <h2 className="text-2xl font-light tracking-tight text-balance">{d.vitrine.avantagesTitre}</h2>
        <p className="mt-2 text-sm text-muted-foreground">{d.vitrine.avantagesTexte}</p>
        <ul className="mt-5 grid gap-2.5 text-sm">
          {avantages.map((a) => (
            <li key={a} className="flex gap-2.5">
              <CheckIcon className="mt-0.5 size-4 shrink-0 text-lointaine" aria-hidden />
              {a}
            </li>
          ))}
        </ul>
        <BoutonLien href="/inscription" size="lg" className="mt-6 h-12 px-6 text-base max-sm:w-full">
          {d.vitrine.creerGratuit}
        </BoutonLien>
      </div>
      <IllustrationRappel className="hidden h-auto w-full xl:block" />
    </Panneau>
  )
}

/** Pour les visiteurs : ce que fait un compte, en demonstrations animees. */
async function Promo() {
  const [m, { stats, nbSources }, d] = await Promise.all([moiOuRien(), vitrine(), dico()])
  if (m) return null
  const { entier } = formateurs(d.locale)
  return <SectionPromo d={d} nbSources={nbSources} ouvertes={stats.ouvertes} entier={entier} />
}

async function Questions() {
  const [{ stats, nbSources }, d] = await Promise.all([vitrine(), dico()])
  const { entier } = formateurs(d.locale)
  const faq = [
    { q: d.vitrine.q1, r: f(d.vitrine.r1, { sources: nbSources, total: entier(stats.retenues) }) },
    { q: d.vitrine.q2, r: d.vitrine.r2 },
    { q: d.vitrine.q3, r: d.vitrine.r3 },
  ]
  return (
    <Panneau className="relative isolate overflow-clip grid gap-6 lg:grid-cols-[18rem_1fr]">
      <Fond image="faq" />
      <div id="questions" className="scroll-mt-24">
        <h2 className="text-xl font-medium sm:text-[1.4rem]">{d.vitrine.faqTitre}</h2>
        <p className="mt-1.5 text-sm text-muted-foreground">{d.vitrine.faqTexte}</p>
      </div>
      <Accordion defaultValue={[faq[0].q]} className="grid gap-2">
        {faq.map((f) => (
          <AccordionItem key={f.q} value={f.q} className="rounded-[22px] border-0 verre-carte px-5 ">
            <AccordionTrigger className="text-base font-normal hover:no-underline">{f.q}</AccordionTrigger>
            <AccordionContent className="text-muted-foreground">{f.r}</AccordionContent>
          </AccordionItem>
        ))}
      </Accordion>
    </Panneau>
  )
}

async function Credits() {
  const [liste, d] = await Promise.all([plans(), dico()])
  const etapes = [
    { icone: BookOpenCheckIcon, titre: d.vitrine.c1Titre, texte: d.vitrine.c1Texte },
    { icone: CircleCheckIcon, titre: d.vitrine.c2Titre, texte: d.vitrine.c2Texte },
    { icone: RotateCcwIcon, titre: d.vitrine.c3Titre, texte: d.vitrine.c3Texte },
  ]
  return (
    <Panneau className="relative isolate overflow-clip">
      <Fond image="pricing" />
      <h2 className="text-xl font-medium sm:text-[1.4rem]">{d.vitrine.creditsTitre}</h2>
      <p className="mt-1.5 text-sm text-muted-foreground">
        {d.vitrine.creditsTexte}
      </p>
      <div className="mt-6 grid gap-3 md:grid-cols-3">
        {etapes.map(({ icone: Icone, titre, texte }) => (
          <div key={titre} className="rounded-[22px] verre-carte p-5 ">
            <span className="grid size-10 place-items-center rounded-full bg-ambre text-ambre-foreground">
              <Icone className="size-5" />
            </span>
            <h3 className="mt-4 font-medium">{titre}</h3>
            <p className="mt-1 text-sm text-muted-foreground">{texte}</p>
          </div>
        ))}
      </div>
      {liste.length > 0 && (
        <>
          <h3 className="mt-10 text-lg font-medium">{d.vitrine.plusCredits}</h3>
          <p className="mt-1 text-sm text-muted-foreground">{d.vitrine.plusCreditsTexte}</p>
          <div className="relative isolate mt-5 grid gap-4 md:grid-cols-3">
            {/* Lumiere derriere la formule mise en avant (la deuxieme) */}
            <span className="halo top-1/2 left-1/2 size-[24rem] -translate-x-1/2 -translate-y-1/2 sm:size-[36rem] [--halo:color-mix(in_oklab,var(--ambre)_30%,transparent)]" />
            {liste.map((p, i) => (
              <CartePlan
                key={p.id}
                plan={p}
                vedette={i === 1}
                action={
                  <BoutonLien href="/abonnement" variant={i === 1 ? "default" : "secondary"} size="lg" className="h-11 w-full">
                    {d.plan.choisirCe}
                  </BoutonLien>
                }
              />
            ))}
          </div>
        </>
      )}
    </Panneau>
  )
}

async function Appel() {
  const [m, { stats }, d] = await Promise.all([moiOuRien(), vitrine(), dico()])
  const { entier } = formateurs(d.locale)
  if (m) return null
  return (
    <section className="relative isolate flex flex-wrap items-center justify-between gap-6 overflow-clip rounded-[30px] bg-primary p-6 text-primary-foreground sm:p-10">
      <Fond image="cta" className="inset-0 [--fond-teinte:currentColor]" />
      <span className="halo halo-derive -top-1/2 right-0 size-[30rem] [--halo:color-mix(in_oklab,var(--ambre)_35%,transparent)]" />
      <p className="max-w-xl text-2xl font-light text-balance sm:text-3xl">
        {f(d.vitrine.appel, { n: entier(stats.ouvertes) })}
      </p>
      <div className="flex flex-wrap gap-2 max-sm:w-full max-sm:*:grow">
        <BoutonLien href="/inscription" size="lg" className="h-12 bg-ambre px-6 text-ambre-foreground hover:bg-ambre/90">
          {d.nav.creerCompte}
        </BoutonLien>
        <BoutonLien href="/connexion" variant="ghost" size="lg" className="h-12 px-6 text-primary-foreground hover:bg-white/10 hover:text-primary-foreground">
          {d.nav.seConnecter}
        </BoutonLien>
      </div>
    </section>
  )
}
