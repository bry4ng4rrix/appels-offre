import {
  BookOpenCheckIcon,
  CalendarRangeIcon,
  CheckIcon,
  CircleCheckIcon,
  FlagIcon,
  GlobeIcon,
  LayersIcon,
  MailIcon,
  MessagesSquareIcon,
  ReceiptIcon,
  RotateCcwIcon,
  SparklesIcon,
  TagIcon,
  type LucideIcon,
} from "lucide-react"
import type { Metadata } from "next"
import Link from "next/link"
import { Suspense } from "react"

import { CartePlan, dureePlan } from "@/components/abonnement/carte-plan"
import { BoutonLien } from "@/components/app/bouton-lien"
import { Panneau } from "@/components/app/coque"
import { NombreAnime } from "@/components/app/nombre-anime"
import { GrilleOffres } from "@/components/offres/carte-offre"
import { ApercuEmail } from "@/components/vitrine/apercu-email"
import { CarteHero } from "@/components/vitrine/carte-hero"
import { Fond } from "@/components/vitrine/fond"
import { Faq, type Question } from "@/components/vitrine/faq"
import { IllustrationAide } from "@/components/vitrine/illustration-aide"
import { Scene } from "@/components/vitrine/scene"
import { SectionPromo } from "@/components/vitrine/promo"
import { ScenesSecteurs } from "@/components/vitrine/scenes-secteurs"
import { Skeleton } from "@/components/ui/skeleton"
import { formateurs } from "@/lib/format"
import { f } from "@/lib/i18n"
import { dico, versions } from "@/lib/i18n/serveur"
import { pointsPublics, vitrine } from "@/lib/public"
import { moiOuRien, plans, reference } from "@/lib/session"
import type { Plan } from "@/lib/api/types"
import { LANGUES } from "@/lib/i18n/langues"

export async function generateMetadata(): Promise<Metadata> {
  return { title: { absolute: (await dico()).titres.accueilComplet }, alternates: await versions("/") }
}

const SITE = process.env.SITE_URL ?? "http://localhost:3000"
// Donnees structurees (schema.org) : le nom, le logo et le contact du site pour les moteurs de recherche.
const DONNEES = JSON.stringify({
  "@context": "https://schema.org",
  "@graph": [
    { "@type": "Organization", "@id": `${SITE}/#organisation`, name: "Label Collectes", url: SITE, logo: `${SITE}/logo-label-encre.png`, email: "contact@labeltechnology.mg" },
    { "@type": "WebSite", name: "Label Collectes", url: SITE, inLanguage: LANGUES, publisher: { "@id": `${SITE}/#organisation` } },
  ],
}).replace(/</g, "\\u003c")

const apres = (s: number) => ({ "--d": `${s}s` }) as React.CSSProperties

export default function Accueil() {
  return (
    <div className="relative isolate grid gap-4">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: DONNEES }} />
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
      <Suspense fallback={<Skeleton className="h-[40rem] w-full rounded-[30px]" />}>
        <Urgentes />
      </Suspense>
      <Suspense fallback={null}>
        <Avantages />
      </Suspense>
      <Suspense fallback={null}>
        <Promo />
      </Suspense>
      <Suspense fallback={null}>
        <Tarifs />
      </Suspense>
      <Suspense fallback={null}>
        <Questions />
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
      {/* Le terrain (photo) et la veille (carte en direct) : la carte deborde sur la photo et dans la gouttiere. */}
      <div className="relative min-w-0">
        {/* eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien */}
        <img
          src="/images/vitrine/heros.webp"
          alt=""
          fetchPriority="high"
          className="aspect-[4/3] w-full rounded-[26px] object-cover shadow-[0_30px_80px_-40px_var(--ombre)] lg:aspect-[5/4]"
        />
        <Link
          href="/offres?etat=actionnables"
          className="absolute top-3 end-3 inline-flex items-center gap-2 rounded-full bg-background/80 py-1.5 ps-1.5 pe-3.5 text-xs font-medium backdrop-blur transition-colors hover:bg-background focus-visible:outline-2 focus-visible:outline-ring"
        >
          <span className="rounded-full bg-urgent px-2 py-0.5 text-white tabular-nums">{entier(stats.urgentes)}</span>
          {d.vitrine.urgentesTitre}
        </Link>
        <div className="relative z-10 -mt-16 ms-6 shadow-[0_24px_60px_-28px_var(--ombre)] sm:-mt-24 sm:ms-16 lg:-ms-12 lg:me-10 rounded-[26px]">
          <CarteHero points={points} libelle={d.carteMonde.heroLien} legende={d.carteMonde.heroLegende} />
        </div>
      </div>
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
      {/* eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien */}
      <img src="/images/vitrine/alerte.webp" alt="" loading="lazy" className="hidden aspect-[4/5] w-full rounded-[22px] object-cover shadow-lg xl:block" />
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
  const [{ stats, nbSources }, ref, d] = await Promise.all([vitrine(), reference().catch(() => null), dico()])
  const { entier } = formateurs(d.locale)
  const t = d.vitrine.faq
  const questions: Question[] = [
    { cat: "general", q: d.vitrine.q1, r: f(d.vitrine.r1, { sources: nbSources, total: entier(stats.retenues) }) },
    { cat: "general", q: d.vitrine.q2, r: d.vitrine.r2 },
    { cat: "general", q: t.qLangues, r: f(t.rLangues, { n: LANGUES.length }) },
    { cat: "compte", q: d.vitrine.q3, r: d.vitrine.r3 },
    { cat: "compte", q: t.qEmail, r: t.rEmail },
    { cat: "credits", q: t.qCredit, r: t.rCredit },
    { cat: "credits", q: t.qJour, r: t.rJour },
    { cat: "credits", q: t.qPayer, r: ref?.paiement_en_ligne ? t.rPayerEnLigne : t.rPayerHorsLigne },
  ]
  return (
    <Panneau className="relative isolate overflow-clip">
      <Fond image="faq" />
      <div className="grid gap-8 lg:grid-cols-[minmax(0,22rem)_minmax(0,1fr)] lg:gap-12">
        <div id="questions" className="min-w-0 scroll-mt-24">
          <h2 className="text-2xl font-light tracking-tight text-balance sm:text-3xl">{t.titre}</h2>
          <p className="mt-2 text-sm leading-relaxed text-muted-foreground">{t.texte}</p>
          <IllustrationAide t={t} question={t.qCredit} />
        </div>
        <Faq questions={questions} t={t} />
      </div>
      <div className="mt-8 flex flex-wrap items-center justify-between gap-4 rounded-[22px] verre-carte p-5 sm:p-6">
        <div className="flex min-w-0 items-center gap-4">
          <span className="grid size-11 shrink-0 place-items-center rounded-full bg-ambre text-ambre-foreground">
            <MessagesSquareIcon className="size-5" aria-hidden />
          </span>
          <div className="min-w-0">
            <p className="font-medium">{t.encore}</p>
            <p className="text-sm text-muted-foreground">{t.equipe}</p>
          </div>
        </div>
        <a
          href="mailto:contact@labeltechnology.mg"
          className="inline-flex min-h-11 items-center gap-2 rounded-full bg-primary px-5 text-sm font-medium text-primary-foreground transition-[background-color,scale] hover:bg-primary/90 active:scale-95 max-sm:w-full max-sm:justify-center"
        >
          <MailIcon className="size-4" aria-hidden />
          {t.ecrire}
          <span className="sr-only">: contact@labeltechnology.mg</span>
        </a>
      </div>
    </Panneau>
  )
}

/** Une photo par type de formule (les formules se reglent dans l'admin : les autres n'en ont pas). */
function photoPlan(x: Plan) {
  const nom = !x.par_jour ? "standard" : x.duree_jours === 30 ? "mensuel" : x.duree_jours === 365 ? "annuel" : null
  return nom ? `/images/vitrine/plans/${nom}.webp` : undefined
}

async function Tarifs() {
  const [liste, ref, d] = await Promise.all([plans(), reference().catch(() => null), dico()])
  const { dollar } = formateurs(d.locale)
  const tt = d.vitrine.tarifs
  const etapes = [
    { icone: BookOpenCheckIcon, titre: d.vitrine.c1Titre, texte: f(d.vitrine.c1Texte, { n: ref?.emails_gratuits ?? 3 }) },
    { icone: CircleCheckIcon, titre: d.vitrine.c2Titre, texte: d.vitrine.c2Texte },
    { icone: RotateCcwIcon, titre: d.vitrine.c3Titre, texte: d.vitrine.c3Texte },
  ]
  const p = d.plan
  const vedetteId = liste.find((x) => x.duree_jours === 365)?.id ?? liste[1]?.id
  const lignes: { icone: LucideIcon; nom: string; valeur: (x: Plan) => string }[] = [
    { icone: TagIcon, nom: tt.prix, valeur: (x) => `${dollar(x.prix)} ${x.par_jour && x.duree_jours ? f(p.parDuree, { j: dureePlan(x.duree_jours, p) }) : p.uneFois}` },
    { icone: MailIcon, nom: tt.credits, valeur: (x) => (x.par_jour ? p.parJour : f(p.enReserve, { n: x.emails })) },
    { icone: CalendarRangeIcon, nom: tt.duree, valeur: (x) => (x.duree_jours ? f(p.pendant, { j: dureePlan(x.duree_jours, p) }) : p.sansLimite) },
    { icone: ReceiptIcon, nom: tt.prixCredit, valeur: (x) => dollar(x.prix_email) },
  ]
  return (
    <Panneau className="relative isolate overflow-clip">
      <Fond image="pricing" />
      <span className="inline-flex items-center gap-1.5 rounded-full bg-accent px-3 py-1 text-xs font-medium text-accent-foreground">
        <MailIcon className="size-3.5" aria-hidden /> {d.vitrine.creditsTitre}
      </span>
      <h2 className="mt-4 max-w-2xl text-2xl leading-tight font-light tracking-tight text-balance sm:text-3xl">{tt.titre}</h2>
      <p className="mt-2 max-w-2xl leading-relaxed text-muted-foreground">
        {tt.texte} {d.vitrine.creditsTexte}
      </p>

      <Scene className="mt-8">
        <ol className="grid gap-3 md:grid-cols-3">
          {etapes.map(({ icone: Icone, titre, texte }, i) => (
            <li key={titre} className="pr-glisse flex gap-4 rounded-[22px] verre-carte p-4" style={apres(0.3 + i * 0.12)}>
              <span className="grid size-10 shrink-0 place-items-center rounded-full bg-ambre text-ambre-foreground">
                <Icone className="size-5" aria-hidden />
              </span>
              <span className="min-w-0">
                <span className="block font-medium">{titre}</span>
                <span className="mt-0.5 block text-sm text-muted-foreground">{texte}</span>
              </span>
            </li>
          ))}
        </ol>
      </Scene>

      {liste.length > 0 && (
        <>
          <h3 className="mt-12 text-lg font-medium">{d.vitrine.plusCredits}</h3>
          <p className="mt-1 max-w-2xl text-sm text-muted-foreground">
            {ref?.paiement_en_ligne ? (
              <>
                {d.abonnement.paiementEnLigne}{" "}
                <a className="font-medium text-foreground underline-offset-4 hover:underline" href="mailto:contact@labeltechnology.mg">
                  contact@labeltechnology.mg
                </a>
                . {d.abonnement.paiementApres}
              </>
            ) : (
              d.vitrine.plusCreditsTexte
            )}
          </p>
          <Scene className="relative isolate mt-6 grid gap-4 md:grid-cols-3">
            {/* Lumiere derriere la formule mise en avant */}
            <span className="halo top-1/2 left-1/2 size-[24rem] -translate-x-1/2 -translate-y-1/2 sm:size-[36rem] [--halo:color-mix(in_oklab,var(--ambre)_30%,transparent)]" />
            {liste.map((x, i) => (
              <CartePlan
                key={x.id}
                plan={x}
                vedette={x.id === vedetteId}
                photo={photoPlan(x)}
                className="pr-monte"
                style={apres(0.1 + i * 0.12)}
                action={
                  <BoutonLien
                    href="/abonnement"
                    variant={x.id === vedetteId ? "default" : "secondary"}
                    size="lg"
                    className="h-11 w-full transition-[background-color,scale] active:scale-[0.98]"
                  >
                    {d.plan.choisirCe}
                  </BoutonLien>
                }
              />
            ))}
          </Scene>

          {liste.length > 1 && (
            <>
              <h3 className="mt-12 text-lg font-medium">{tt.comparer}</h3>
              {/* Sur mobile, un critere par carte : rien a faire defiler de cote. */}
              <div className="mt-4 grid gap-3 md:hidden">
                {lignes.map(({ icone: Icone, nom, valeur }) => (
                  <div key={nom} className="rounded-[22px] verre-carte p-4">
                    <p className="flex items-center gap-2 text-sm font-medium">
                      <Icone className="size-4 shrink-0 text-lointaine" aria-hidden />
                      {nom}
                    </p>
                    <dl className="mt-3 grid gap-2 text-sm">
                      {liste.map((x) => (
                        <div key={x.id} className="flex items-baseline justify-between gap-3">
                          <dt className="flex items-center gap-1.5 text-muted-foreground">
                            {x.id === vedetteId && <span className="size-1.5 shrink-0 rounded-full bg-ambre" aria-hidden />}
                            {x.nom}
                          </dt>
                          <dd className="text-end">{valeur(x)}</dd>
                        </div>
                      ))}
                    </dl>
                  </div>
                ))}
              </div>
              <div className="mt-4 hidden overflow-x-auto rounded-[22px] verre-carte md:block">
                <table className="w-full min-w-[36rem] text-sm">
                  <thead>
                    <tr className="border-b">
                      <th scope="col" className="sticky start-0 bg-popover/95 px-4 py-3 text-start font-medium text-muted-foreground">
                        {tt.critere}
                      </th>
                      {liste.map((x) => (
                        <th key={x.id} scope="col" className={`px-4 py-3 text-start font-medium ${x.id === vedetteId ? "bg-ambre/10" : ""}`}>
                          <span className="flex flex-wrap items-center gap-2">
                            {x.nom}
                            {x.id === vedetteId && <span className="rounded-full bg-ambre px-2 py-0.5 text-[0.7rem] text-ambre-foreground">{p.recommande}</span>}
                          </span>
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {lignes.map(({ icone: Icone, nom, valeur }) => (
                      <tr key={nom} className="border-b last:border-0">
                        <th scope="row" className="sticky start-0 bg-popover/95 px-4 py-3 text-start font-normal text-muted-foreground">
                          <span className="flex items-center gap-2">
                            <Icone className="size-4 shrink-0 text-lointaine" aria-hidden />
                            {nom}
                          </span>
                        </th>
                        {liste.map((x) => (
                          <td key={x.id} className={`px-4 py-3 ${x.id === vedetteId ? "bg-ambre/10" : ""}`}>
                            {valeur(x)}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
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
      {/* Photo d'equipe sous un voile de la couleur du bandeau : le texte reste lisible */}
      {/* eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien */}
      <img src="/images/vitrine/equipe.webp" alt="" loading="lazy" className="absolute inset-0 -z-20 size-full object-cover object-[center_40%]" />
      <div aria-hidden className="absolute inset-0 -z-10 bg-gradient-to-r from-primary via-primary/90 to-primary/70" />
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
