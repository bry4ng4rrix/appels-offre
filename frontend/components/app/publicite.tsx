"use client"

import { XIcon } from "lucide-react"
import Link from "next/link"
import { usePathname } from "next/navigation"
import Script from "next/script"
import { useEffect, useState, useSyncExternalStore } from "react"

import { sansLangue } from "@/components/app/rail"
import { useDico } from "@/components/app/traductions"
import { Button } from "@/components/ui/button"
import type { Reference } from "@/lib/api/types"

type Pub = Reference["publicite"]
const CHOIX = "lc_cookies" // "oui" | "non" : reponse au bandeau cookies
const FERME = "lc_bandeau_ferme" // texte du bandeau ferme par le visiteur
// AdSense seulement sur les pages publiques de contenu, jamais la ou l'on paie ou gere son compte.
const SANS_ANNONCES = /^\/(abonnement|profil|compte|notifications|admin|connexion|inscription|mot-de-passe|verifier-email|confidentialite|conditions|mentions-legales)/

declare global {
  interface Window {
    dataLayer?: unknown[]
    gtag?: (...args: unknown[]) => void
    lcAds?: { id: string; inscription: string; paiement: string }
  }
}

/** Valeur du localStorage, suivie (undefined au rendu serveur : pas encore lue). */
function useStockage(cle: string) {
  return useSyncExternalStore(
    (rappel) => {
      window.addEventListener("lc:stockage", rappel)
      window.addEventListener("storage", rappel)
      return () => {
        window.removeEventListener("lc:stockage", rappel)
        window.removeEventListener("storage", rappel)
      }
    },
    () => localStorage.getItem(cle),
    () => undefined,
  )
}

function ecrire(cle: string, valeur: string) {
  localStorage.setItem(cle, valeur)
  window.dispatchEvent(new Event("lc:stockage"))
}

/** Bandeau defilant (si active dans l'admin), bandeau cookies et scripts Google apres accord. */
export function Publicite({ pub }: { pub: Pub }) {
  const google = Boolean(pub.google_ads_id || pub.adsense_client)
  return (
    <>
      {pub.bandeau_actif && pub.bandeau_texte && <Ruban texte={pub.bandeau_texte} lien={pub.bandeau_lien ?? ""} />}
      {google && <Google pub={pub} />}
    </>
  )
}

function Ruban({ texte, lien }: { texte: string; lien: string }) {
  const d = useDico()
  if (useStockage(FERME) === texte) return null
  const phrase = (
    <span className="flex shrink-0 items-center gap-10 pe-10">
      {[0, 1, 2].map((i) => (
        <span key={i} className="whitespace-nowrap">
          {texte}
        </span>
      ))}
    </span>
  )
  const defile = (
    <span className="ruban flex w-max">
      {phrase}
      <span aria-hidden className="flex">{phrase}</span>
    </span>
  )
  return (
    <div className="relative flex items-center bg-ambre text-sm font-medium text-ambre-foreground">
      <div className="min-w-0 flex-1 overflow-hidden py-2" dir="ltr">
        {lien.startsWith("/") ? (
          <Link href={lien} className="block">{defile}</Link>
        ) : lien ? (
          <a href={lien} target="_blank" rel="noopener noreferrer" className="block">{defile}</a>
        ) : (
          defile
        )}
      </div>
      <button
        type="button"
        aria-label={d.cookies.fermerBandeau}
        className="grid size-9 shrink-0 place-items-center hover:bg-black/10"
        onClick={() => ecrire(FERME, texte)}
      >
        <XIcon className="size-4" />
      </button>
    </div>
  )
}

function Google({ pub }: { pub: Pub }) {
  const d = useDico()
  const chemin = sansLangue(usePathname())
  // undefined : pas encore lu (rendu serveur) ; null : le visiteur n'a pas repondu.
  const choix = useStockage(CHOIX)
  const [rouvert, setRouvert] = useState(false)
  useEffect(() => {
    const rouvrir = () => setRouvert(true)
    window.addEventListener("lc:cookies", rouvrir)
    return () => window.removeEventListener("lc:cookies", rouvrir)
  }, [])
  const repondre = (v: "oui" | "non") => {
    ecrire(CHOIX, v)
    setRouvert(false)
    // Un refus apres un accord : les scripts deja charges partent au rechargement.
    if (v === "non" && choix === "oui") location.reload()
  }
  const ads = pub.google_ads_id ?? ""
  return (
    <>
      {choix === "oui" && ads && (
        <>
          <Script src={`https://www.googletagmanager.com/gtag/js?id=${ads}`} strategy="afterInteractive" />
          <Script id="gtag-init" strategy="afterInteractive">
            {`window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag('js',new Date());gtag('config',${JSON.stringify(ads)});window.lcAds=${JSON.stringify({ id: ads, inscription: pub.google_ads_inscription ?? "", paiement: pub.google_ads_paiement ?? "" })};`}
          </Script>
        </>
      )}
      {/* shortcut: une fois charge, AdSense reste jusqu'au rechargement, meme en naviguant vers une page sans annonces. */}
      {choix === "oui" && pub.adsense_client && !SANS_ANNONCES.test(chemin) && (
        <Script
          src={`https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=${pub.adsense_client}`}
          strategy="afterInteractive"
          crossOrigin="anonymous"
        />
      )}
      {(choix === null || rouvert) && (
        <div
          role="dialog"
          aria-label={d.cookies.gerer}
          className="fixed inset-x-3 bottom-24 z-50 mx-auto flex max-w-2xl flex-wrap items-center gap-3 rounded-[22px] border bg-popover p-4 text-sm text-popover-foreground shadow-xl md:bottom-4"
        >
          <p className="min-w-60 flex-1 leading-relaxed">
            {d.cookies.texte}{" "}
            <Link href="/confidentialite" className="underline underline-offset-4">
              {d.titres.confidentialite}
            </Link>
          </p>
          <div className="flex gap-2">
            <Button variant="outline" onClick={() => repondre("non")}>{d.cookies.refuser}</Button>
            <Button onClick={() => repondre("oui")}>{d.cookies.accepter}</Button>
          </div>
        </div>
      )}
    </>
  )
}

/** Lien « Cookies » du pied de page : rouvre le bandeau, s'il a deja ete montre (Google configure). */
export function LienCookies() {
  const d = useDico()
  if (useStockage(CHOIX) == null) return null
  return (
    <button type="button" className="hover:text-foreground" onClick={() => window.dispatchEvent(new Event("lc:cookies"))}>
      {d.cookies.gerer}
    </button>
  )
}

/** Conversion Google Ads (inscription, paiement). Sans accord cookies, rien n'est envoye. */
export function Conversion({ type, valeur, transaction }: { type: "inscription" | "paiement"; valeur?: number; transaction?: string }) {
  useEffect(() => {
    let essais = 0
    // gtag se charge apres l'accord : on l'attend quelques secondes.
    const t = setInterval(() => {
      const ads = window.lcAds
      if (ads && window.gtag) {
        clearInterval(t)
        if (ads[type])
          window.gtag("event", "conversion", {
            send_to: `${ads.id}/${ads[type]}`,
            ...(valeur !== undefined && { value: valeur, currency: "USD" }),
            ...(transaction && { transaction_id: transaction }),
          })
      } else if (++essais > 20) clearInterval(t)
    }, 500)
    return () => clearInterval(t)
  }, [type, valeur, transaction])
  return null
}
