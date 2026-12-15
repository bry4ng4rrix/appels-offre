import {
  ArrowDownIcon,
  BellIcon,
  CalendarX2Icon,
  CheckIcon,
  ChevronDownIcon,
  CompassIcon,
  FileTextIcon,
  GiftIcon,
  InboxIcon,
  LanguagesIcon,
  LayersIcon,
  LockIcon,
  MailIcon,
  MapPinIcon,
  RepeatIcon,
  SearchIcon,
  SearchXIcon,
  ShieldCheckIcon,
  SlidersHorizontalIcon,
  SparklesIcon,
  SplitIcon,
  UserXIcon,
  XIcon,
  type LucideIcon,
} from "lucide-react"

import { BoutonLien } from "@/components/app/bouton-lien"
import { MarqueAO } from "@/components/app/marque"
import { IconeSecteur } from "@/components/offres/icone-secteur"
import DriftWall from "@/components/vitrine/drift-wall"
import { Fond, type ImageFond } from "@/components/vitrine/fond"
import { Scene } from "@/components/vitrine/scene"
import { f, type Dico } from "@/lib/i18n"
import { LANGUES, NOMS, type Langue } from "@/lib/i18n/langues"

// Section « Une veille qui travaille pour vous » de l'accueil des visiteurs. Les maquettes
// montrent des fonctions reelles (email du jour, score, criteres, CV prive) avec des donnees
// fictives, signalees « Exemple ». Animations : globals.css (pr-*), jouees une fois par Scene.

type T = Dico["promo"]
type Css = React.CSSProperties & Record<`--${string}`, string | number>
type Secteur = keyof Dico["vitrine"]["secteurs"]

const apres = (s: number): Css => ({ "--d": `${s}s` })
const ton = (jours: number) =>
  jours <= 7 ? "bg-urgent/12 text-urgent" : jours <= 21 ? "bg-proche/15 text-proche" : "bg-lointaine/15 text-lointaine"
const OMBRE = "shadow-[0_24px_60px_-36px_var(--ombre)]"

const OFFRES_EMAIL = [
  { cle: "o1", secteur: "eau", score: 94, jours: 5 },
  { cle: "o2", secteur: "education", score: 88, jours: 12 },
  { cle: "o3", secteur: "energie", score: 81, jours: 19 },
] as const

export function SectionPromo({ d, nbSources, ouvertes, essais, entier }: { d: Dico; nbSources: number; ouvertes: number; essais: number; entier: (n: number) => string }) {
  const t = d.promo
  return (
    <section id="pourquoi" aria-labelledby="pourquoi-titre" className="verre relative isolate min-w-0 overflow-clip rounded-[30px] p-5 sm:p-8 lg:p-12">
      <header className="max-w-2xl">
        <h2 id="pourquoi-titre" className="text-3xl leading-tight font-light tracking-tight text-balance sm:text-4xl">
          {t.titre}
        </h2>
        <p className="mt-3 leading-relaxed text-muted-foreground">{t.texte}</p>
      </header>
      <div className="mt-10 grid gap-14 lg:mt-14 lg:gap-20">
        <Bloc image="problem" sens="large" recit={<Recit large icone={SplitIcon} textes={t.avant} />} demo={<AvantApres t={t} d={d} />} />
        <Separateur />
        <Bloc image="notifications" photo="email" recit={<Recit icone={MailIcon} textes={t.email} />} demo={<BoiteMail t={t} d={d} />} />
        <Separateur />
        <Bloc image="recommendations" sens="demo" photo="correspondance" recit={<Recit icone={SparklesIcon} textes={t.match} />} demo={<Correspondance t={t} />} />
        <Separateur />
        <Bloc image="search" sens="large" recit={<Recit large icone={SlidersHorizontalIcon} textes={t.criteres} photo="criteres" />} demo={<Criteres t={t} d={d} entier={entier} />} />
        <Separateur />
        <Bloc image="discovery" sens="demo" recit={<Recit icone={CompassIcon} textes={t.decouverte} />} demo={<Decouverte t={t} d={d} />} />
        <Separateur />
        <Bloc image="centralization"
          sens="large"
          recit={<Recit large icone={LayersIcon} textes={{ ...t.sources, texte: f(t.sources.texte, { n: entier(nbSources) }) }} photo="sources" />}
          demo={<Sources t={t} d={d} nbSources={nbSources} entier={entier} />}
        />
        <Separateur />
        <Bloc image="languages"
          sens="demo"
          photo="langues"
          recit={<Recit icone={LanguagesIcon} textes={{ ...t.langues, label: f(t.langues.label, { n: LANGUES.length }), texte: f(t.langues.texte, { n: LANGUES.length }) }} />}
          demo={<Langues t={t} d={d} />}
        />
        <Separateur />
        <Bloc image="security" photo="donnees" recit={<Recit icone={ShieldCheckIcon} textes={t.donnees} />} demo={<Donnees t={t} d={d} />} />
        <AppelFinal t={t} d={d} ouvertes={ouvertes} essais={essais} entier={entier} />
      </div>
    </section>
  )
}

/* ---------- Mise en page ---------- */

function Bloc({
  recit,
  demo,
  image,
  photo,
  sens = "texte",
}: {
  recit: React.ReactNode
  demo: React.ReactNode
  image: ImageFond
  /** Photo du terrain (public/images/vitrine/<photo>.webp) : derriere la demo sur ordinateur,
   *  comme la carte sur la photo du heros ; entre le texte et la demo sur mobile. */
  photo?: string
  sens?: "texte" | "demo" | "large"
}) {
  const grille = {
    texte: "lg:grid-cols-[minmax(0,24rem)_minmax(0,1fr)]",
    demo: "lg:grid-cols-[minmax(0,1fr)_minmax(0,24rem)]",
    large: "",
  }[sens]
  return (
    <div className={`grid grid-cols-1 items-center gap-8 lg:gap-14 ${grille}`}>
      {recit}
      {photo && (
        // eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien
        <img src={`/images/vitrine/${photo}.webp`} alt="" loading="lazy" className="aspect-[16/10] w-full max-w-md rounded-[22px] object-cover shadow-lg lg:hidden" />
      )}
      <div className={`relative isolate min-w-0 ${sens === "demo" ? "lg:order-first" : ""} ${photo ? "lg:mt-24" : ""}`}>
        <Fond image={image} className="-inset-x-6 -inset-y-10 sm:-inset-x-16 sm:-inset-y-20" />
        {photo && (
          // eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien
          <img
            src={`/images/vitrine/${photo}.webp`}
            alt=""
            loading="lazy"
            className={`absolute -top-28 -z-5 hidden aspect-[4/3] w-[44%] rounded-[24px] object-cover shadow-[0_30px_70px_-35px_var(--ombre)] lg:block ${sens === "demo" ? "-start-8" : "-end-8"}`}
          />
        )}
        <div
          aria-hidden
          className="absolute -inset-6 -z-10 bg-[radial-gradient(closest-side,color-mix(in_oklab,var(--marque)_20%,transparent),transparent)]"
        />
        {demo}
      </div>
    </div>
  )
}

type Textes = { label: string; titre: string; texte: string; b1: string; b2: string; b3: string }

function Recit({ icone: Icone, textes, large = false, photo }: { icone: LucideIcon; textes: Textes; large?: boolean; photo?: string }) {
  const entete = (
    <div>
      <span className="inline-flex items-center gap-1.5 rounded-full bg-accent px-3 py-1 text-xs font-medium text-accent-foreground">
        <Icone className="size-3.5" aria-hidden /> {textes.label}
      </span>
      <h3 className="mt-4 text-2xl leading-tight font-light tracking-tight text-balance sm:text-[2rem]">{textes.titre}</h3>
    </div>
  )
  const corps = (
    <div>
      <p className="leading-relaxed text-muted-foreground">{textes.texte}</p>
      <ul className="mt-5 grid gap-2.5 text-sm">
        {[textes.b1, textes.b2, textes.b3].map((b) => (
          <li key={b} className="flex gap-2.5">
            <CheckIcon className="mt-0.5 size-4 shrink-0 text-lointaine" aria-hidden />
            {b}
          </li>
        ))}
      </ul>
      {photo && (
        <>
          {/* eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien */}
          <img src={`/images/vitrine/${photo}.webp`} alt="" loading="lazy" className="mt-6 aspect-[16/10] w-full max-w-sm rounded-[20px] object-cover shadow-lg ring-1 ring-border" />
        </>
      )}
    </div>
  )
  if (large)
    return (
      <div className="grid min-w-0 gap-4 lg:grid-cols-2 lg:gap-14">
        {entete}
        <div className="lg:pt-11">{corps}</div>
      </div>
    )
  return (
    <div className="grid min-w-0 gap-3">
      {entete}
      {corps}
    </div>
  )
}

function Separateur() {
  return (
    <div aria-hidden className="flex items-center gap-3">
      <span className="h-px flex-1 bg-linear-to-r from-transparent to-foreground/15" />
      <span className="size-1.5 rounded-full bg-ambre" />
      <span className="h-px flex-1 bg-linear-to-l from-transparent to-foreground/15" />
    </div>
  )
}

/** Une fenetre d'application schematisee. Avec `aria`, tout son contenu est une image decrite. */
function Fenetre({
  titre,
  icone,
  exemple,
  aria,
  className = "",
  style,
  children,
}: {
  titre: string
  icone: React.ReactNode
  exemple: string
  aria?: string
  className?: string
  style?: Css
  children: React.ReactNode
}) {
  return (
    <div
      role={aria ? "img" : undefined}
      aria-label={aria}
      style={style}
      className={`min-w-0 overflow-hidden rounded-[22px] bg-popover text-popover-foreground ring-1 ring-border transition-transform duration-500 hover:-translate-y-1 ${OMBRE} ${className}`}
    >
      <div className="flex items-center gap-2 border-b px-4 py-2.5">
        <span className="flex shrink-0 gap-1.5" aria-hidden>
          <span className="size-2.5 rounded-full bg-urgent/50" />
          <span className="size-2.5 rounded-full bg-ambre/60" />
          <span className="size-2.5 rounded-full bg-lointaine/50" />
        </span>
        <span className="ml-1.5 flex min-w-0 items-center gap-1.5 text-xs text-muted-foreground [&>svg]:shrink-0">
          {icone}
          <span className="truncate">{titre}</span>
        </span>
        <span className="ml-auto shrink-0 rounded-full bg-ambre/20 px-2 py-0.5 text-xs">{exemple}</span>
      </div>
      {children}
    </div>
  )
}

function LigneOffre({
  secteur,
  titre,
  sousTitre,
  score,
  jours,
  prefixe,
  className = "",
  style,
}: {
  secteur: string
  titre: string
  sousTitre?: string
  score?: number
  jours: number
  prefixe: string
  className?: string
  style?: Css
}) {
  return (
    <div className={`flex min-w-0 items-center gap-3 rounded-2xl bg-muted px-3 py-2.5 ${className}`} style={style}>
      <span className="grid size-8 shrink-0 place-items-center rounded-xl bg-accent text-accent-foreground">
        <IconeSecteur code={secteur} className="size-4" />
      </span>
      <span className="min-w-0 flex-1">
        <span className="block truncate text-sm">{titre}</span>
        {sousTitre && <span className="block truncate text-xs text-muted-foreground">{sousTitre}</span>}
      </span>
      {score !== undefined && (
        <span className="shrink-0 rounded-full bg-lointaine/15 px-2 py-0.5 text-xs font-medium text-lointaine tabular-nums">{score} %</span>
      )}
      <span className={`shrink-0 rounded-full px-2 py-0.5 text-xs font-medium tabular-nums ${ton(jours)}`}>
        {prefixe}
        {jours}
      </span>
    </div>
  )
}

function EnTeteEmail({ sujet, className = "", style }: { sujet: string; className?: string; style?: Css }) {
  return (
    <div className={`flex min-w-0 items-center gap-3 ${className}`} style={style}>
      <MarqueAO className="size-9 text-[0.8rem]" pastille="ring-popover" />
      <span className="min-w-0 flex-1">
        <span className="flex justify-between gap-2 text-sm font-medium">
          Label Collectes <span className="font-normal text-muted-foreground tabular-nums">07:00</span>
        </span>
        <span className="block truncate text-sm text-muted-foreground">{sujet}</span>
      </span>
    </div>
  )
}

/* ---------- Avant, apres ---------- */

const NOTES = [
  { cle: "d1", icone: LayersIcon, r: "-3deg" },
  { cle: "d2", icone: RepeatIcon, r: "2deg" },
  { cle: "d3", icone: CalendarX2Icon, r: "-1.5deg" },
  { cle: "d4", icone: UserXIcon, r: "2.5deg" },
  { cle: "d5", icone: SearchXIcon, r: "-2deg" },
] as const

function AvantApres({ t, d }: { t: T; d: Dico }) {
  const a = t.avant
  return (
    <Scene className="relative grid gap-4 lg:grid-cols-2 lg:gap-8">
      <figure className="flex min-w-0 flex-col gap-4 rounded-[26px] bg-urgent/6 p-4 ring-1 ring-urgent/20 sm:p-5">
        <p className="flex items-center gap-2 text-sm font-medium text-urgent">
          <XIcon className="size-4" aria-hidden /> {a.sans}
        </p>
        <Fenetre aria={a.ariaSans} exemple={t.exemple} titre={a.recherche} icone={<SearchIcon className="size-3.5" />} className="flex flex-1 flex-col">
          <div className="flex gap-1 overflow-hidden border-b bg-muted px-2 pt-2" aria-hidden>
            {t.sources.noms.split(", ").map((s) => (
              <span key={s} className="max-w-28 min-w-12 shrink truncate rounded-t-lg bg-background/25 px-2.5 py-1.5 text-xs text-muted-foreground">
                {s}
              </span>
            ))}
            <span className="px-1.5 py-1 text-xs text-muted-foreground">+</span>
          </div>
          <div className="flex flex-wrap items-start gap-2.5 p-4 sm:p-5">
            {NOTES.map(({ cle, icone: Icone, r }, i) => (
              <p
                key={cle}
                className={`pr-tombe flex items-center gap-2 rounded-xl px-3 py-2.5 text-xs leading-snug shadow-sm ${cle === "d3" ? "bg-urgent/15 text-urgent" : "bg-ambre/25"}`}
                style={{ "--r": r, "--d": `${0.15 + i * 0.18}s` } as Css}
              >
                <Icone className="size-3.5 shrink-0" aria-hidden />
                {a[cle]}
              </p>
            ))}
            {/* Polaroid epingle parmi les notes : la recherche a la main, decourageante */}
            <span aria-hidden className="pr-tombe rounded-sm bg-white p-1.5 pb-4 shadow-md" style={{ "--r": "3deg", "--d": "1.1s" } as Css}>
              {/* eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien */}
              <img src="/images/vitrine/avant.webp" alt="" loading="lazy" className="h-20 w-28 object-cover" />
            </span>
          </div>
          {/* Des resultats de recherche sans interet, en barres grises. */}
          <div className="grid flex-1 content-end gap-3 px-4 pb-5 sm:px-5" aria-hidden>
            {["w-4/5", "w-3/5", "w-2/3"].map((l) => (
              <span key={l} className="grid gap-1.5 opacity-60">
                <span className={`h-2 rounded-full bg-foreground/25 ${l}`} />
                <span className="h-2 w-2/5 rounded-full bg-foreground/12" />
              </span>
            ))}
          </div>
        </Fenetre>
        <figcaption className="mt-auto text-sm text-muted-foreground italic">{a.citationSans}</figcaption>
      </figure>

      <span
        aria-hidden
        className="pr-pop z-10 grid size-11 place-items-center justify-self-center rounded-full bg-primary text-primary-foreground shadow-lg lg:absolute lg:top-1/2 lg:left-1/2 lg:-translate-x-1/2 lg:-translate-y-1/2"
        style={apres(1.2)}
      >
        <ArrowDownIcon className="size-5 lg:-rotate-90" />
      </span>

      <figure className="flex min-w-0 flex-col gap-4 rounded-[26px] bg-lointaine/8 p-4 ring-1 ring-lointaine/25 sm:p-5">
        <p className="flex items-center gap-2 text-sm font-medium text-lointaine">
          <CheckIcon className="size-4" aria-hidden /> {a.avec}
        </p>
        <Fenetre aria={a.ariaAvec} exemple={t.exemple} titre={t.email.boite} icone={<InboxIcon className="size-3.5" />}>
          <div className="grid gap-2.5 p-4 sm:p-5">
            <EnTeteEmail sujet={d.vitrine.emailSujet} className="pr-arrive pb-1" style={apres(1.5)} />
            {OFFRES_EMAIL.map((o, i) => (
              <LigneOffre
                key={o.cle}
                secteur={o.secteur}
                titre={t.email[o.cle]}
                score={o.score}
                jours={o.jours}
                prefixe={d.echeance.prefixe}
                className="pr-monte"
                style={apres(1.85 + i * 0.15)}
              />
            ))}
            <p className="pr-monte pt-1 text-xs text-muted-foreground" style={apres(2.4)}>
              {a.trie}
            </p>
          </div>
        </Fenetre>
        <figcaption className="mt-auto text-sm text-muted-foreground italic">{a.citationAvec}</figcaption>
      </figure>
    </Scene>
  )
}

/* ---------- Email du jour ---------- */

function Courriel({
  de,
  photo,
  sujet,
  quand,
  label = false,
  nouveau,
  className = "",
  style,
}: {
  de: string
  /** Visage de l'expediteur (les emails de Label Collectes portent la marque) */
  photo?: string
  sujet: string
  quand: string
  label?: boolean
  nouveau?: string
  className?: string
  style?: Css
}) {
  return (
    <li className={`flex min-w-0 gap-3 px-4 py-3 ${label ? "" : "opacity-60"} ${nouveau ? "bg-ambre/10" : ""} ${className}`} style={style}>
      {label ? (
        <MarqueAO className="mt-0.5 size-7 text-[0.62rem]" pastille="ring-popover" />
      ) : (
        // eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien
        <img src={photo} alt="" className="mt-0.5 size-7 shrink-0 rounded-full object-cover" />
      )}
      <span className="min-w-0 flex-1">
        <span className="flex items-center justify-between gap-2 text-xs">
          <span className={`truncate ${nouveau ? "font-semibold" : "font-medium"}`}>{de}</span>
          <span className="shrink-0 text-muted-foreground tabular-nums">{quand}</span>
        </span>
        <span className="mt-0.5 block truncate text-xs text-muted-foreground">{sujet}</span>
        {nouveau && (
          <span className="pr-pop mt-1.5 inline-block rounded-full bg-urgent/15 px-2 py-0.5 text-xs font-medium text-urgent" style={apres(1.6)}>
            {nouveau}
          </span>
        )}
      </span>
    </li>
  )
}

function BoiteMail({ t, d }: { t: T; d: Dico }) {
  const e = t.email
  return (
    <Scene className="relative pb-6 sm:pb-8">
      <Fenetre aria={e.aria} exemple={t.exemple} titre={e.boite} icone={<InboxIcon className="size-3.5" />}>
        <div className="grid md:grid-cols-[minmax(0,14rem)_minmax(0,1fr)]">
          <ul className="grid grid-cols-1 content-start divide-y border-b md:border-r md:border-b-0">
            <Courriel label de="Label Collectes" sujet={d.vitrine.emailSujet} quand="07:00" nouveau={e.nouveau} className="pr-arrive" style={apres(1.1)} />
            <Courriel label de="Label Collectes" sujet={e.sujetHier} quand={e.hier} className="pr-arrive" style={apres(0.6)} />
            <Courriel de={e.autre1} photo="/images/avatars/equipe.webp" sujet={e.autre1Sujet} quand={e.hier} />
            <Courriel label de="Label Collectes" sujet={e.sujetLundi} quand={e.lundi} className="pr-arrive" style={apres(0.1)} />
            <Courriel de={e.autre2} photo="/images/avatars/comptabilite.webp" sujet={e.autre2Sujet} quand={e.lundi} />
          </ul>
          <div className="pr-monte grid content-start gap-2.5 p-4 sm:p-5" style={apres(1.7)}>
            <EnTeteEmail sujet={d.vitrine.emailSujet} className="border-b pb-3" />
            <p className="text-sm text-muted-foreground">{e.bonjour}</p>
            {OFFRES_EMAIL.map((o, i) => (
              <LigneOffre
                key={o.cle}
                secteur={o.secteur}
                titre={e[o.cle]}
                sousTitre={e[`${o.cle}Org` as const]}
                score={o.score}
                jours={o.jours}
                prefixe={d.echeance.prefixe}
                className="pr-monte"
                style={apres(2 + i * 0.15)}
              />
            ))}
            <span className="pr-monte mt-1 justify-self-start rounded-full bg-primary px-4 py-2 text-xs font-medium text-primary-foreground" style={apres(2.5)}>
              {e.consulter}
            </span>
          </div>
        </div>
      </Fenetre>
      <div
        aria-hidden
        className={`pr-pop absolute bottom-0 left-4 hidden w-72 items-center gap-3 rounded-2xl bg-popover px-4 py-3 ring-1 ring-border sm:flex lg:-left-6 ${OMBRE}`}
        style={apres(2.9)}
      >
        <span className="grid size-8 shrink-0 place-items-center rounded-full bg-ambre/20 text-proche">
          <BellIcon className="size-4" />
        </span>
        <span className="min-w-0">
          <span className="block text-xs font-medium">{e.toast}</span>
          <span className="block truncate text-xs text-muted-foreground">{d.vitrine.emailSujet}</span>
        </span>
      </div>
    </Scene>
  )
}

/* ---------- Correspondance ---------- */

const OFFRES_MATCH = [
  { cle: "o1", score: 96 },
  { cle: "o2", score: 91 },
  { cle: "o3", score: 87 },
] as const

function Anneau({ score, delai }: { score: number; delai: number }) {
  const style = { "--fin": score, "--d": `${delai}s` } as Css
  return (
    <span className="relative grid size-14 shrink-0 place-items-center">
      <svg viewBox="0 0 44 44" className="absolute inset-0 -rotate-90" aria-hidden>
        <circle cx="22" cy="22" r="19" fill="none" strokeWidth="4" className="stroke-lointaine/15" />
        <circle cx="22" cy="22" r="19" fill="none" strokeWidth="4" strokeLinecap="round" pathLength={100} className="pr-anneau stroke-lointaine" style={style} />
      </svg>
      <span className="text-sm font-medium tabular-nums">
        <span className="pr-n" style={style} /> %
      </span>
    </span>
  )
}

function Correspondance({ t }: { t: T }) {
  const m = t.match
  return (
    <div className="grid gap-3">
      <Scene role="img" aria-label={m.aria} className="relative grid items-stretch gap-3 md:grid-cols-[minmax(0,15rem)_3.5rem_minmax(0,1fr)] md:gap-0">
        <div className={`pr-glisse self-center rounded-[22px] bg-popover p-4 ring-1 ring-border sm:p-5 ${OMBRE}`} style={apres(0.1)}>
          <div className="flex items-center gap-3">
            {/* eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien */}
            <img src="/images/avatars/profil.webp" alt="" className="size-11 shrink-0 rounded-full object-cover ring-2 ring-ambre" />
            <span className="min-w-0">
              <span className="block text-xs text-muted-foreground">{m.profil}</span>
              <span className="block leading-snug font-medium">{m.metier}</span>
              <span className="block text-xs text-muted-foreground">{m.experience}</span>
            </span>
          </div>
          <p className="mt-4 text-xs text-muted-foreground">{m.competences}</p>
          <div className="mt-1.5 flex flex-wrap gap-1.5">
            {m.listeCompetences.split(", ").map((c) => (
              <span key={c} className="rounded-full bg-accent px-2.5 py-1 text-xs text-accent-foreground">
                {c}
              </span>
            ))}
          </div>
          <p className="mt-3 text-xs text-muted-foreground">{m.secteurs}</p>
          <div className="mt-1.5 flex flex-wrap gap-1.5">
            {[m.secteur1, m.secteur2].map((s) => (
              <span key={s} className="rounded-full bg-muted px-2.5 py-1 text-xs">
                {s}
              </span>
            ))}
          </div>
          <p className="mt-3 flex items-center gap-1.5 text-xs text-muted-foreground">
            <MapPinIcon className="size-3.5 shrink-0" /> {m.lieu}
          </p>
        </div>

        <svg aria-hidden viewBox="0 0 100 300" preserveAspectRatio="none" className="hidden h-full w-full md:block">
          {[50, 150, 250].map((y, i) => {
            const chemin = `M0 150 C55 150 45 ${y} 100 ${y}`
            return (
              <g key={y} fill="none" className="stroke-lointaine">
                <path d={chemin} pathLength={1} strokeWidth={2} strokeOpacity={0.35} className="pr-trace" style={apres(0.5 + i * 0.12)} />
                <path d={chemin} pathLength={1} strokeWidth={5} strokeLinecap="round" className="pr-perle" style={apres(1.5 + i * 0.12)} />
              </g>
            )
          })}
        </svg>

        <div className="grid grid-rows-3 gap-3">
          {OFFRES_MATCH.map((o, i) => (
            <div key={o.cle} className={`pr-monte flex min-w-0 items-center gap-3 rounded-[20px] bg-popover p-3 ring-1 ring-border sm:gap-4 sm:p-4 ${OMBRE}`} style={apres(0.85 + i * 0.15)}>
              <Anneau score={o.score} delai={1.05 + i * 0.15} />
              <span className="min-w-0 flex-1">
                <span className="block truncate font-medium">{m[o.cle]}</span>
                <span className="block truncate text-xs text-muted-foreground">{m[`${o.cle}Org` as const]}</span>
                <span className="mt-2 flex flex-wrap gap-1">
                  {[m.critereCompetences, m.critereSecteur, m.critereLieu].map((c) => (
                    <span key={c} className="inline-flex items-center gap-1 rounded-full bg-lointaine/12 px-2 py-0.5 text-xs text-lointaine">
                      <CheckIcon className="size-3" /> {c}
                    </span>
                  ))}
                </span>
              </span>
            </div>
          ))}
        </div>
        <span className="absolute -top-3 right-3 rounded-full bg-ambre px-2.5 py-0.5 text-xs font-medium text-ambre-foreground">{t.exemple}</span>
      </Scene>
      <p className="text-xs text-muted-foreground">{m.note}</p>
    </div>
  )
}

/* ---------- Criteres ---------- */

// Un nombre par etape : avant tout critere, puis apres chacun des cinq (cf. pr-defile).
const COMPTES = [9412, 1280, 236, 141, 27, 9]
const RESULTATS = [
  { cle: "r1", jours: 12 },
  { cle: "r2", jours: 19 },
  { cle: "r3", jours: 26 },
] as const

function Criteres({ t, d, entier }: { t: T; d: Dico; entier: (n: number) => string }) {
  const c = t.criteres
  const lignes = [
    [d.filtres.secteur, c.secteur],
    [d.filtres.pays, c.pays],
    [d.profil.typesOffres, c.type],
    [d.profil.motsCles, c.motsCles],
    [c.dateLimite, c.echeance],
  ]
  return (
    <Scene>
      <Fenetre aria={c.aria} exemple={t.exemple} titre={c.fenetre} icone={<SlidersHorizontalIcon className="size-3.5" />}>
        <div className="grid gap-5 p-4 sm:p-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.15fr)] lg:gap-8">
          <ul className="grid content-start gap-2">
            {lignes.map(([libelle, valeur], i) => (
              <li key={libelle} className="flex min-w-0 items-center justify-between gap-3 rounded-2xl bg-muted px-4 py-2.5">
                <span className="shrink-0 text-sm text-muted-foreground">{libelle}</span>
                <span className="relative isolate inline-flex min-w-0 items-center gap-1.5 rounded-full px-3 py-1 text-sm ring-1 ring-border">
                  <span aria-hidden className="pr-fond absolute inset-0 -z-10 rounded-full bg-accent" style={apres(0.3 + i * 0.48)} />
                  <CheckIcon className="pr-pop size-3.5 shrink-0 text-lointaine" style={apres(0.3 + i * 0.48)} />
                  <span className="truncate">{valeur}</span>
                </span>
              </li>
            ))}
          </ul>
          <div className="grid min-w-0 content-start gap-2.5">
            <div className="grid gap-0.5">
              <span className="block h-12 overflow-hidden text-5xl leading-12 font-light tabular-nums">
                <span className="pr-defile flex flex-col">
                  {COMPTES.map((n) => (
                    <span key={n}>{entier(n)}</span>
                  ))}
                </span>
              </span>
              <span className="text-sm text-muted-foreground">{c.resultats}</span>
            </div>
            <p className="mb-1 text-xs text-muted-foreground">{c.maj}</p>
            {RESULTATS.map((r, i) => (
              <LigneOffre
                key={r.cle}
                secteur="eau"
                titre={c[r.cle]}
                sousTitre={c.pays}
                jours={r.jours}
                prefixe={d.echeance.prefixe}
                className="pr-monte"
                style={apres(2.4 + i * 0.15)}
              />
            ))}
          </div>
        </div>
      </Fenetre>
    </Scene>
  )
}

/* ---------- Decouverte ---------- */

const DECOUVERTES: { cle: "o1" | "o2" | "o3" | "o4"; secteur: Secteur; place: string; vers: [number, number] }[] = [
  { cle: "o1", secteur: "sante", place: "md:col-start-1 md:row-start-1", vers: [31, 31] },
  { cle: "o2", secteur: "education", place: "md:col-start-3 md:row-start-1", vers: [69, 31] },
  { cle: "o3", secteur: "finance", place: "md:col-start-1 md:row-start-3", vers: [31, 69] },
  { cle: "o4", secteur: "eau", place: "md:col-start-3 md:row-start-3", vers: [69, 69] },
]

function Decouverte({ t, d }: { t: T; d: Dico }) {
  const o = t.decouverte
  return (
    <Scene role="img" aria-label={o.aria} className="relative isolate grid grid-cols-2 gap-3 md:grid-cols-3 md:grid-rows-3 md:gap-4">
      <svg aria-hidden viewBox="0 0 100 100" preserveAspectRatio="none" className="pointer-events-none absolute inset-0 -z-10 hidden size-full md:block">
        {DECOUVERTES.map(({ cle, vers: [x, y] }, i) => (
          <line key={cle} x1="50" y1="50" x2={x} y2={y} pathLength={1} strokeWidth={0.35} className="pr-trace stroke-ambre" style={apres(0.35 + i * 0.3)} />
        ))}
      </svg>
      <div className="pr-pop col-span-2 grid place-items-center md:col-span-1 md:col-start-2 md:row-start-2" style={apres(0.1)}>
        <span className="grid justify-items-center gap-0.5 rounded-[22px] bg-primary px-6 py-4 text-primary-foreground shadow-xl">
          <SparklesIcon className="mb-1 size-5 text-ambre" />
          <span className="text-xs opacity-75">{o.votre}</span>
          <span className="text-lg font-medium">{o.competence}</span>
        </span>
      </div>
      {DECOUVERTES.map(({ cle, secteur, place }, i) => (
        <div
          key={cle}
          className={`pr-monte flex min-w-0 flex-col gap-2 overflow-hidden rounded-[20px] bg-popover p-3.5 ring-1 ring-border transition-transform duration-500 hover:-translate-y-1 sm:p-4 ${OMBRE} ${place}`}
          style={apres(0.6 + i * 0.3)}
        >
          {/* Photo du secteur (la meme que la grille des secteurs), en bandeau bord a bord */}
          {/* eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien */}
          <img src={`/images/secteurs/${secteur}.webp`} alt="" loading="lazy" className="-mx-3.5 -mt-3.5 mb-1 h-20 object-cover sm:-mx-4 sm:-mt-4 sm:h-24" />
          <span className="flex min-w-0 items-center gap-2 text-xs text-muted-foreground">
            <span className="grid size-7 shrink-0 place-items-center rounded-lg bg-accent text-accent-foreground">
              <IconeSecteur code={secteur} className="size-3.5" />
            </span>
            <span className="truncate">{d.vitrine.secteurs[secteur]}</span>
          </span>
          <span className="text-sm leading-snug font-medium">{o[cle]}</span>
          <span className="mt-auto self-start rounded-lg bg-ambre/20 px-2 py-0.5 text-xs">{o.hors}</span>
          <span className="text-xs text-muted-foreground">{o.grace}</span>
        </div>
      ))}
      <span className="absolute -top-3 right-3 rounded-full bg-ambre px-2.5 py-0.5 text-xs font-medium text-ambre-foreground">{t.exemple}</span>
    </Scene>
  )
}

/* ---------- Sources ---------- */

const OFFRES_SOURCES: { cle: "o1" | "o2" | "o3" | "o4"; secteur: Secteur; jours: number }[] = [
  { cle: "o1", secteur: "construction", jours: 4 },
  { cle: "o2", secteur: "energie", jours: 11 },
  { cle: "o3", secteur: "informatique", jours: 17 },
  { cle: "o4", secteur: "sante", jours: 28 },
]

function Sources({ t, d, nbSources, entier }: { t: T; d: Dico; nbSources: number; entier: (n: number) => string }) {
  const s = t.sources
  const noms = s.noms.split(", ")
  const pastilles = [...noms, f(s.autres, { n: entier(Math.max(nbSources - noms.length, 0)) })]
  return (
    <Scene role="img" aria-label={s.aria} className="relative grid gap-3 md:grid-cols-[minmax(0,12rem)_5rem_minmax(0,1fr)] md:gap-0">
      <ul className="flex flex-wrap gap-2 md:grid md:grid-rows-6 md:gap-2">
        {pastilles.map((n, i) => (
          <li
            key={n}
            className={`pr-glisse flex items-center gap-2 self-center justify-self-start rounded-full px-3.5 py-2 text-sm ring-1 ring-border ${i === noms.length ? "bg-accent text-accent-foreground" : "bg-popover"}`}
            style={apres(0.1 + i * 0.08)}
          >
            <span className="size-2 shrink-0 rounded-full bg-lointaine" />
            {n}
          </li>
        ))}
      </ul>
      <svg aria-hidden viewBox="0 0 100 600" preserveAspectRatio="none" className="hidden h-full w-full md:block">
        {pastilles.map((n, i) => {
          const y = 50 + i * 100
          const chemin = `M0 ${y} C55 ${y} 45 300 100 300`
          return (
            <g key={n} fill="none" className="stroke-lointaine">
              <path d={chemin} pathLength={1} strokeWidth={2} strokeOpacity={0.35} className="pr-trace" style={apres(0.55 + i * 0.06)} />
              <path d={chemin} pathLength={1} strokeWidth={5} strokeLinecap="round" className="pr-perle" style={apres(1.4 + i * 0.1)} />
            </g>
          )
        })}
      </svg>
      <ArrowDownIcon className="mx-auto size-5 text-lointaine md:hidden" aria-hidden />
      <Fenetre exemple={t.exemple} titre={s.fenetre} icone={<LayersIcon className="size-3.5" />} className="pr-monte self-center" style={apres(0.9)}>
        <div className="grid gap-2.5 p-4 sm:p-5">
          <div className="mb-1 flex flex-wrap gap-2">
            {[d.filtres.secteur, d.filtres.pays, t.criteres.dateLimite].map((filtre) => (
              <span key={filtre} className="inline-flex items-center gap-1 rounded-full px-3 py-1 text-xs ring-1 ring-border">
                {filtre} <ChevronDownIcon className="size-3.5 text-muted-foreground" />
              </span>
            ))}
          </div>
          {OFFRES_SOURCES.map((o, i) => (
            <LigneOffre
              key={o.cle}
              secteur={o.secteur}
              titre={s[o.cle]}
              sousTitre={d.vitrine.secteurs[o.secteur]}
              jours={o.jours}
              prefixe={d.echeance.prefixe}
              className="pr-monte"
              style={apres(1.2 + i * 0.12)}
            />
          ))}
        </div>
      </Fenetre>
    </Scene>
  )
}

/* ---------- Langues ---------- */

/** Les langues de l'app : un mur de drapeaux qui derivent (DriftWall de React Bits, decoratif) ;
 *  leurs noms restent pour les lecteurs d'ecran. La langue du lecteur ouvre le mur. */
function Langues({ t, d }: { t: T; d: Dico }) {
  const actuelle = d.locale.slice(0, 2) as Langue
  const debut = Math.max(LANGUES.indexOf(actuelle), 0)
  const items = [...LANGUES.slice(debut), ...LANGUES.slice(0, debut)].map((l) => ({ image: `/images/drapeaux/${l}.svg`, title: NOMS[l], href: undefined }))
  return (
    <div className="relative">
      {/* Voile sombre propre a ce bloc, sous le mur et sur l'image de fond. */}
      <div
        aria-hidden
        className="absolute -inset-x-6 -inset-y-10 -z-10 bg-[radial-gradient(closest-side,var(--voile)_55%,transparent)] [--voile:rgb(0_0_0/.22)] sm:-inset-x-16 sm:-inset-y-20 dark:[--voile:rgb(0_0_0/.55)]"
      />
      <div className="h-80 sm:h-[30rem]">
        <DriftWall
          items={items}
          columns={5}
          tileWidth={144}
          tileHeight={108}
          gap={16}
          radius={10}
          speed={28}
          dim={0.9}
          lift={48}
          fade={0.55}
          overlayColor="var(--background)"
        />
      </div>
      {/* Le mur est decoratif : la liste des langues reste pour les lecteurs d'ecran. */}
      <ul className="sr-only">
        {LANGUES.map((l) => (
          <li key={l} lang={l}>
            {NOMS[l]}
            {l === actuelle && <span lang={d.locale}>, {t.langues.actuelle}</span>}
          </li>
        ))}
      </ul>
    </div>
  )
}

/* ---------- Vos donnees ---------- */

function Donnees({ t, d }: { t: T; d: Dico }) {
  const o = t.donnees
  const jour = new Intl.DateTimeFormat(d.locale, { weekday: "narrow", timeZone: "UTC" })
  // 1er janvier 2024 : un lundi, premier jour d'envoi possible (lundi = 0 dans les preferences).
  const jours = Array.from({ length: 7 }, (_, i) => jour.format(Date.UTC(2024, 0, 1 + i)))
  return (
    <Scene className="relative">
      <Fenetre aria={o.aria} exemple={t.exemple} titre={d.profil.ongletPreferences} icone={<SlidersHorizontalIcon className="size-3.5" />}>
        <div className="grid grid-cols-1 gap-5 p-4 sm:p-6">
          <div className="flex items-center justify-between gap-3">
            <span className="text-sm font-medium">{d.profil.alertes}</span>
            <span className="relative h-6 w-10 shrink-0 rounded-full bg-foreground/15">
              <span className="pr-fond absolute inset-0 rounded-full bg-lointaine" style={apres(0.4)} />
              <span className="pr-bascule absolute top-1 left-1 size-4 rounded-full bg-white shadow" style={apres(0.4)} />
            </span>
          </div>
          <div>
            <p className="text-xs text-muted-foreground">{d.profil.joursEmail}</p>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {jours.map((j, i) => (
                <span
                  key={i}
                  className={`relative isolate grid size-8 place-items-center rounded-full text-xs ring-1 ${i < 5 ? "font-medium text-lointaine ring-lointaine/40" : "text-muted-foreground ring-border"}`}
                >
                  {i < 5 && <span aria-hidden className="pr-fond absolute inset-0 -z-10 rounded-full bg-lointaine/15" style={apres(0.7 + i * 0.08)} />}
                  {j}
                </span>
              ))}
            </div>
          </div>
          <div>
            <p className="text-xs text-muted-foreground">{d.profil.contenuEmail}</p>
            <ul className="mt-2 grid grid-cols-1 gap-2">
              {[d.profil.contenus.offres, d.profil.contenus.echeances, d.profil.contenus.abonnement].map((c, i) => (
                <li key={c} className="flex min-w-0 items-center gap-2.5 text-sm">
                  <span className="grid size-4.5 shrink-0 place-items-center rounded-md bg-lointaine text-white">
                    <CheckIcon className="pr-pop size-3" style={apres(1.3 + i * 0.12)} />
                  </span>
                  <span className="min-w-0 truncate">{c}</span>
                </li>
              ))}
            </ul>
          </div>
          <div className="flex min-w-0 items-center gap-3 rounded-2xl bg-muted px-3 py-2.5">
            <FileTextIcon className="size-4 shrink-0 text-muted-foreground" />
            <span className="shrink-0 text-sm">{o.cv}</span>
            <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-lointaine/15 px-2 py-0.5 text-xs font-medium text-lointaine">
              <LockIcon className="size-3" /> {o.prive}
            </span>
            <span className="ml-auto shrink-0 rounded-full px-3 py-1 text-xs ring-1 ring-border">{d.profil.supprimer}</span>
          </div>
        </div>
      </Fenetre>
      <span aria-hidden className={`absolute -top-7 right-24 hidden size-16 place-items-center rounded-2xl bg-popover ring-1 ring-border sm:grid ${OMBRE}`}>
        <svg viewBox="0 0 24 24" className="size-8 stroke-lointaine" fill="none" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
          <path
            pathLength={1}
            className="pr-trace"
            style={apres(0.2)}
            d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"
          />
          <path pathLength={1} className="pr-trace" style={apres(1)} d="m9 12 2 2 4-4" />
        </svg>
      </span>
    </Scene>
  )
}

/* ---------- Appel final ---------- */

function AppelFinal({ t, d, ouvertes, essais, entier }: { t: T; d: Dico; ouvertes: number; essais: number; entier: (n: number) => string }) {
  return (
    <div className="relative isolate mt-2 grid items-center gap-8 overflow-clip rounded-[26px] bg-primary px-6 py-10 text-primary-foreground sm:px-10 sm:py-14 md:grid-cols-[minmax(0,1fr)_minmax(0,16rem)] lg:grid-cols-[minmax(0,1fr)_minmax(0,26rem)] lg:px-14">
      <div
        aria-hidden
        className="absolute inset-0 -z-20 bg-[radial-gradient(45%_70%_at_100%_0%,color-mix(in_oklab,var(--ambre)_32%,transparent),transparent),radial-gradient(40%_80%_at_0%_100%,color-mix(in_oklab,var(--marque)_30%,transparent),transparent)]"
      />
      <Fond image="cta" className="inset-0 [--fond-teinte:currentColor]" />
      <span className="halo halo-derive -top-1/3 -right-[10%] size-[26rem] sm:size-[40rem] [--halo:color-mix(in_oklab,var(--ambre)_40%,transparent)]" />
      <div className="min-w-0">
        <h3 className="max-w-2xl text-3xl leading-tight font-light tracking-tight text-balance sm:text-4xl">{t.cta.titre}</h3>
        <p className="mt-4 max-w-xl leading-relaxed opacity-80">{t.cta.texte}</p>
        <div className="mt-8 flex flex-wrap gap-3 max-sm:*:grow">
          <BoutonLien
            href="/inscription"
            size="lg"
            className="h-auto min-h-12 max-w-full bg-ambre px-6 py-3 text-base whitespace-normal text-ambre-foreground hover:bg-ambre/90"
          >
            {t.cta.creer}
          </BoutonLien>
          <BoutonLien
            href="/carte"
            variant="ghost"
            size="lg"
            className="h-auto min-h-12 max-w-full px-6 py-3 text-base whitespace-normal text-primary-foreground ring-1 ring-current/30 hover:bg-current/10 hover:text-primary-foreground"
          >
            {t.cta.decouvrir}
          </BoutonLien>
        </div>
        <div className="mt-6 grid gap-1 text-sm opacity-80">
          <p className="flex gap-2">
            <GiftIcon className="mt-0.5 size-4 shrink-0 text-ambre" aria-hidden />
            {d.vitrine.c1Titre}. {f(d.vitrine.c1Texte, { n: essais })}
          </p>
          {ouvertes > 0 && <p className="pl-6">{f(t.cta.ouvertes, { n: entier(ouvertes) })}</p>}
        </div>
      </div>
      {/* eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien */}
      <img src="/images/vitrine/contrat.webp" alt="" loading="lazy" className="hidden aspect-square w-full rounded-[22px] object-cover shadow-xl ring-1 ring-white/15 md:block" />
    </div>
  )
}
