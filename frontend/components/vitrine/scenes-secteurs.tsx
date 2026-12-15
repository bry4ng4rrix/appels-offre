import { existsSync } from "node:fs"
import { join } from "node:path"

import Link from "next/link"

/** Scenes animees des secteurs (page d'accueil). Meme dessin a plat que l'illustration des
 *  pages de connexion ; le decor suit le theme, les animations sont dans globals.css (sc-*).
 *  Une photo public/images/secteurs/<code>.webp (format 10:7, ~800x560) remplace le dessin. */

const decor = "fill-muted-foreground/35"
const trait = "stroke-muted-foreground/60"
type Style = React.CSSProperties & { "--d"?: string }

function Construction() {
  return (
    <>
      {/* Immeuble en chantier, un ouvrier sur la dalle */}
      <rect x="96" y="58" width="48" height="42" className="fill-muted-foreground/20" />
      {[96, 118, 140].map((x) => <rect key={x} x={x} y="56" width="4" height="44" className="fill-muted-foreground/45" />)}
      {[56, 78].map((y) => <rect key={y} x="94" y={y} width="52" height="4" className="fill-muted-foreground/55" />)}
      <rect x="103" y="64" width="10" height="9" fill="#f3d68f" opacity=".75" />
      <rect x="125" y="86" width="10" height="9" fill="#f3d68f" opacity=".75" />
      <rect x="128" y="44" width="7" height="12" rx="3" fill="#589c80" />
      <circle cx="131.5" cy="40" r="3.6" fill="#8d5524" />
      <path d="M127.4 39.6a4.1 4.1 0 0 1 8.2 0Z" className="fill-ambre" />
      {/* Grue : mat, fleche, contrepoids */}
      <rect x="36" y="20" width="7" height="80" className="fill-ambre" />
      <path d="M36 28l7 9-7 9 7 9-7 9 7 9-7 9 7 9" fill="none" stroke="#132228" strokeOpacity=".35" strokeWidth="1" />
      <path d="M39.5 5 16 16M39.5 5 146 16" className={trait} strokeWidth="1" />
      <path d="M36 16h7l-3.5-11Z" className="fill-ambre" />
      <rect x="14" y="15" width="134" height="5" rx="1" className="fill-ambre" />
      <rect x="15" y="20" width="14" height="10" rx="1" className="fill-muted-foreground/70" />
      {/* Chariot, cable et poutre : va-et-vient le long de la fleche */}
      <g className="sc-chariot">
        <rect x="104" y="20" width="10" height="4" className="fill-muted-foreground/80" />
        <path d="M109 24v20" className="stroke-foreground/60" strokeWidth="1" />
        <path d="M106 44h6l-3 4Z" className="fill-foreground/70" />
        <rect x="94" y="48" width="30" height="5" rx="1" fill="#b45309" />
      </g>
    </>
  )
}

function Enseignement() {
  const craie = "#f5eed2"
  return (
    <>
      {/* Tableau sur pieds : la craie ecrit, une figure au coin */}
      <rect x="66" y="76" width="3" height="24" className={decor} />
      <rect x="134" y="76" width="3" height="24" className={decor} />
      <rect x="54" y="22" width="92" height="56" rx="3" fill="#b45309" />
      <rect x="58" y="26" width="84" height="48" rx="1.5" fill="#2f4f46" />
      <rect className="sc-ecrit" x="65" y="34" width="38" height="3" rx="1.5" fill={craie} />
      <rect className="sc-ecrit" style={{ "--d": ".7s" } as Style} x="65" y="44" width="30" height="3" rx="1.5" fill={craie} />
      <rect className="sc-ecrit" style={{ "--d": "1.4s" } as Style} x="65" y="54" width="42" height="3" rx="1.5" fill={craie} />
      <path d="M116 64l9-16 9 16Z" fill="none" stroke={craie} strokeOpacity=".8" strokeWidth="1.4" strokeLinejoin="round" />
      <circle cx="125" cy="38" r="6" fill="none" stroke={craie} strokeOpacity=".8" strokeWidth="1.4" />
      <rect x="58" y="74" width="84" height="3" fill="#8a4515" />
      {/* Enseignante, la baguette vers le tableau */}
      <rect x="20" y="78" width="6" height="22" rx="3" fill="#57534e" />
      <rect x="29" y="78" width="6" height="22" rx="3" fill="#57534e" />
      <path d="M16 58q11-8 23 0l1 22H15Z" fill="#f2bca4" />
      <rect x="25" y="47" width="5" height="7" rx="2" fill="#8d5524" />
      <circle cx="27.5" cy="42" r="7" fill="#8d5524" />
      <path d="M20.5 41a7 7 0 0 1 14-1q-6-3-10 1-2 2-4 0Z" fill="#2b1d14" />
      <circle cx="21" cy="37" r="3.6" fill="#2b1d14" />
      <g className="sc-montre">
        <path d="M35 61l12-9" fill="none" stroke="#f2bca4" strokeWidth="5" strokeLinecap="round" />
        <path d="M47 52l15-14" fill="none" stroke="#57534e" strokeWidth="1.6" strokeLinecap="round" />
      </g>
    </>
  )
}

function Piece({ y }: { y: number }) {
  return (
    <>
      <ellipse cx="30" cy={y + 5} rx="12" ry="3.5" fill="#b07a10" />
      <rect x="18" y={y} width="24" height="5" fill="#b07a10" />
      <ellipse cx="30" cy={y} rx="12" ry="3.5" className="fill-ambre" />
    </>
  )
}

function Finance() {
  const barres = [
    { x: 62, h: 22, c: "#bcdccb", d: "0s" },
    { x: 82, h: 34, c: "#f3d68f", d: ".3s" },
    { x: 102, h: 28, c: "#f2bca4", d: ".6s" },
    { x: 122, h: 48, c: "var(--ambre)", d: ".9s" },
  ]
  return (
    <>
      {/* Une piece tombe sur la pile ; les barres montent, la tendance se trace */}
      <Piece y={91} />
      <Piece y={85} />
      <Piece y={79} />
      <g className="sc-piece">
        <Piece y={73} />
      </g>
      {barres.map((b) => (
        <rect key={b.x} className="sc-barre" style={{ "--d": b.d } as Style} x={b.x} y={100 - b.h} width="14" height={b.h} rx="2" fill={b.c} />
      ))}
      <path className="sc-trace" pathLength={100} d="M60 66 82 52l20 7 26-28m-7 1 7-1-1 7" fill="none" stroke="#7cc3a5" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
    </>
  )
}

function Energie() {
  const fil = "M42 30Q80 54 116 60"
  return (
    <>
      {/* Pylone : le courant file jusqu'a la maison, dont la fenetre s'allume */}
      <path d="M21 100 30 26l9 74" fill="none" className={trait} strokeWidth="2.6" strokeLinejoin="round" />
      <path d="M24 80h12M26 62h8M24 80l10-18M36 80 26 62M27 46h6" fill="none" className={trait} strokeWidth="1.4" />
      <path d="M17 30h26M20 40h20" fill="none" className={trait} strokeWidth="2.2" strokeLinecap="round" />
      <path d="M0 36Q9 37 17 30" fill="none" className="stroke-muted-foreground/50" strokeWidth="1.2" />
      <path d={fil} fill="none" className="stroke-muted-foreground/50" strokeWidth="1.2" />
      <path className="sc-courant" pathLength={100} d={fil} fill="none" stroke="var(--ambre)" strokeWidth="2.6" strokeLinecap="round" />
      <rect x="114" y="62" width="34" height="38" className="fill-muted-foreground/25" />
      <path d="M110 64 131 46l21 18Z" className="fill-muted-foreground/45" />
      <rect className="sc-lumiere" x="121" y="71" width="11" height="10" rx="1" fill="var(--ambre)" />
      <rect x="137" y="80" width="7" height="20" rx="1" className="fill-muted-foreground/45" />
    </>
  )
}

function Sante() {
  return (
    <>
      {/* Moniteur : le pouls se dessine ; le centre de sante et sa croix qui bat */}
      <rect x="36" y="76" width="4" height="24" className={decor} />
      <rect x="26" y="98" width="24" height="3" rx="1.5" className={decor} />
      <rect x="12" y="40" width="56" height="36" rx="4" fill="#132228" className="stroke-border" />
      <path className="sc-pouls" pathLength={100} d="M16 60h12l4-10 5 18 4-14 3 6h20" fill="none" stroke="#7cc3a5" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
      <rect x="80" y="46" width="66" height="54" className="fill-muted-foreground/20" />
      <rect x="76" y="42" width="74" height="6" rx="1" className={decor} />
      <rect x="88" y="56" width="12" height="10" rx="1" fill="#bcdccb" opacity=".6" />
      <rect x="126" y="56" width="12" height="10" rx="1" fill="#bcdccb" opacity=".6" />
      <rect x="106" y="74" width="14" height="26" rx="1" fill="#bcdccb" opacity=".4" />
      <circle cx="113" cy="28" r="10" fill="#f5eed2" />
      <g className="sc-coeur">
        <rect x="110" y="21" width="6" height="14" rx="1" fill="var(--urgent)" />
        <rect x="106" y="25" width="14" height="6" rx="1" fill="var(--urgent)" />
      </g>
    </>
  )
}

function Informatique() {
  const lignes = [
    { x: 38, y: 50, l: 22, c: "var(--ambre)", d: "0s" },
    { x: 42, y: 57, l: 30, c: "#7cc3a5", d: ".5s" },
    { x: 42, y: 64, l: 18, c: "#f2bca4", d: "1s" },
    { x: 38, y: 71, l: 12, c: "#f5eed2", d: "1.5s" },
  ]
  return (
    <>
      {/* Portable sur un bureau : le code s'ecrit ; une baie de serveurs clignote */}
      <rect x="14" y="84" width="96" height="4" rx="1" className={decor} />
      <rect x="20" y="88" width="3" height="12" className={decor} />
      <rect x="101" y="88" width="3" height="12" className={decor} />
      <rect x="30" y="42" width="62" height="40" rx="3" fill="#132228" className="stroke-border" />
      <rect x="33" y="45" width="56" height="34" rx="1.5" fill="#1d3a3f" />
      {lignes.map((l) => (
        <rect key={l.y} className="sc-ecrit" style={{ "--d": l.d } as Style} x={l.x} y={l.y} width={l.l} height="3" rx="1.5" fill={l.c} />
      ))}
      <rect className="sc-clignote" x="53" y="70" width="2" height="5" fill="#f5eed2" />
      <path d="M24 82h74l-4 3H28Z" className="fill-muted-foreground/60" />
      <rect x="118" y="40" width="28" height="60" rx="2" className="fill-muted-foreground/30" />
      {[46, 60, 74, 88].map((y, i) => (
        <g key={y}>
          <rect x="122" y={y} width="20" height="9" rx="1" className="fill-muted-foreground/45" />
          <circle className="sc-clignote" style={{ "--d": `${i * 0.35}s` } as Style} cx="138.5" cy={y + 4.5} r="1.6" fill="#7cc3a5" />
        </g>
      ))}
    </>
  )
}

function Eau() {
  const goutte = "M113 76c-2 3-3 4.5-3 6a3 3 0 0 0 6 0c0-1.5-1-3-3-6Z"
  return (
    <>
      {/* Chateau d'eau : la conduite remplit un seau au robinet */}
      <path d="M27 100 36 50M57 100 48 50M31 82l22-14M31 68l22 14" fill="none" className={trait} strokeWidth="2.4" strokeLinecap="round" />
      <rect x="22" y="24" width="40" height="28" rx="7" fill="#4f9db8" />
      <rect x="22" y="24" width="40" height="8" rx="4" fill="#6ec1d6" />
      <path d="M42 36c-3 4-4.5 6-4.5 8a4.5 4.5 0 0 0 9 0c0-2-1.5-4-4.5-8Z" fill="#f5eed2" opacity=".85" />
      <path d="M42 52v8h71v6" fill="none" className="stroke-muted-foreground/60" strokeWidth="4" strokeLinejoin="round" />
      <rect x="106" y="65" width="14" height="6" rx="2" className="fill-muted-foreground/70" />
      {["0s", ".47s", ".94s"].map((d) => (
        <path key={d} className="sc-goutte" style={{ "--d": d } as Style} d={goutte} fill="#6ec1d6" />
      ))}
      <path d="M99 86h28l-3 14h-22Z" fill="#f2bca4" />
      <ellipse cx="113" cy="88" rx="12" ry="2.2" fill="#6ec1d6" />
      <ellipse className="sc-onde" cx="113" cy="88" rx="9" ry="1.8" fill="none" stroke="#f5eed2" strokeWidth="1" />
    </>
  )
}

function Transport() {
  return (
    <>
      {/* Camion sur une route qui defile */}
      <path className="sc-route stroke-foreground/35" d="M0 96h160" strokeWidth="1.5" />
      <g className="sc-cahot">
        <rect x="30" y="56" width="64" height="32" rx="2" fill="#bcdccb" />
        <rect x="38" y="66" width="44" height="4" rx="2" className="fill-ambre" />
        <path d="M94 64h20l11 13v11H94Z" className="fill-ambre" />
        <path d="M99 68h13l7 9H99Z" fill="#132228" opacity=".75" />
        <rect x="28" y="87" width="99" height="3" rx="1" fill="#3f3f46" />
      </g>
      {[48, 70, 112].map((x) => (
        <g key={x}>
          <circle cx={x} cy="93" r="6.5" fill="#27272a" />
          <g className="sc-roue">
            <circle cx={x} cy="93" r="3" fill="#a8a29e" />
            <path d={`M${x - 3} 93h6`} stroke="#27272a" strokeWidth="1.2" />
          </g>
        </g>
      ))}
    </>
  )
}

export const SECTEURS = [
  { code: "construction", Scene: Construction },
  { code: "education", Scene: Enseignement },
  { code: "finance", Scene: Finance },
  { code: "energie", Scene: Energie },
  { code: "sante", Scene: Sante },
  { code: "informatique", Scene: Informatique },
  { code: "eau", Scene: Eau },
  { code: "transport", Scene: Transport },
] as const

export type CodeSecteur = (typeof SECTEURS)[number]["code"]

/** La photo du secteur, si elle a ete deposee dans public/ (lu au rendu de la page). */
function photo(code: CodeSecteur) {
  const chemin = `/images/secteurs/${code}.webp`
  return existsSync(join(process.cwd(), "public", chemin)) ? chemin : null
}

/** Place de chaque secteur dans la mosaique (4 colonnes ; 2 sur mobile) : la construction en
 *  grande tuile, le transport en bandeau, les autres en carres. */
const TUILE: Partial<Record<CodeSecteur, string>> = {
  construction: "col-span-2 row-span-2",
  transport: "col-span-2",
}

/** Une photo par secteur (sinon sa scene dessinee), son nombre d'offres ouvertes ; un clic ouvre la liste filtree. */
export function ScenesSecteurs({ noms, nombre }: { noms: Record<CodeSecteur, string>; nombre: (code: CodeSecteur) => string }) {
  return (
    <ul className="grid auto-rows-[9.5rem] grid-cols-2 gap-2 sm:auto-rows-[11rem] sm:gap-3 md:grid-cols-4 lg:auto-rows-[12.5rem]">
      {SECTEURS.map(({ code, Scene }) => {
        const src = photo(code)
        return (
          <li key={code} className={TUILE[code] ?? ""}>
            <Link
              href={`/offres?secteur=${code}`}
              className={`group relative isolate flex size-full flex-col justify-end overflow-hidden rounded-[22px] p-3.5 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring sm:p-4 ${src ? "text-white" : "bg-muted"}`}
            >
              {src ? (
                <>
                  {/* eslint-disable-next-line @next/next/no-img-element -- images.unoptimized : next/image n'apporterait rien */}
                  <img
                    src={src}
                    alt=""
                    loading="lazy"
                    className="absolute inset-0 -z-20 size-full object-cover transition-transform duration-500 ease-out group-hover:scale-[1.04] motion-reduce:transition-none"
                  />
                  {/* Voile en bas : le nom reste lisible sur n'importe quelle photo */}
                  <span aria-hidden className="absolute inset-0 -z-10 bg-linear-to-t from-black/80 via-black/25 to-transparent" />
                </>
              ) : (
                <svg viewBox="0 0 160 112" className="absolute inset-x-0 top-2 -z-10 mx-auto h-3/4 w-auto" aria-hidden>
                  <Scene />
                </svg>
              )}
              <span className={`font-medium ${code === "construction" ? "text-xl sm:text-2xl" : "text-sm sm:text-base"}`}>{noms[code]}</span>
              <span className={`text-xs tabular-nums ${src ? "text-white/80" : "text-muted-foreground"}`}>{nombre(code)}</span>
            </Link>
          </li>
        )
      })}
    </ul>
  )
}
