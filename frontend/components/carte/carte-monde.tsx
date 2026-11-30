"use client"

import "leaflet/dist/leaflet.css"

import type * as Leaflet from "leaflet"
import { AnimatePresence, motion } from "motion/react"
import { ArrowRightIcon, MinusIcon, PlusIcon, RotateCcwIcon, XIcon } from "lucide-react"
import Link from "next/link"
import { useEffect, useMemo, useRef, useState } from "react"

import { useDico } from "@/components/app/traductions"
import { Button } from "@/components/ui/button"
import { lienOffre } from "@/lib/liens"
import { f } from "@/lib/i18n"
import { cn } from "@/lib/utils"

export type Point = {
  lieu: string
  lat: number
  lon: number
  total: number
  marches: number
  emplois: number
  urgentes: number
  exemples?: { id: string; titre: string }[]
}

// Fond "epure" : le trace du site reprojete en Mercator (84 N a 56 S), comme les tuiles.
const CADRE: Leaflet.LatLngBoundsExpression = [[-56, -180], [84, 180]]
const MONDE: Leaflet.LatLngBoundsExpression = [[-85, -180], [85, 180]]
const ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services"
const VUES = ["simple", "plan", "satellite"] as const
type Vue = (typeof VUES)[number]

type Props = { points: Point[]; connecte: boolean; parametres: string }

const PASTILLE = "absolute inset-0 rounded-full border-2 border-card transition-colors duration-200"
const teinte = (p: Point, actif: boolean) =>
  actif ? "bg-primary" : p.urgentes > 0 ? "bg-ambre/80 hover:bg-ambre" : "bg-ambre/45 hover:bg-ambre/70"

export function CarteMonde({ points, connecte, parametres }: Props) {
  const d = useDico()
  const c = d.carteMonde
  const fr = new Intl.NumberFormat(d.locale)
  const [choisi, setChoisi] = useState<Point | null>(null)
  const [vue, setVue] = useState<Vue>("simple")
  const conteneur = useRef<HTMLDivElement>(null)
  const pastilles = useRef(new Map<string, Element>())
  const [carte, setCarte] = useState<{ L: typeof Leaflet; map: Leaflet.Map; fonds: Record<Vue, Leaflet.Layer>; points: Leaflet.LayerGroup } | null>(null)

  const max = Math.max(1, ...points.map((p) => p.total))
  // Les plus gros dessous, pour que les petits restent cliquables.
  const tries = useMemo(() => [...points].sort((a, b) => b.total - a.total), [points])
  const pressants = useMemo(() => new Set(tries.filter((p) => p.urgentes > 0).slice(0, 14).map((p) => p.lieu)), [tries])

  const ensemble = (map: Leaflet.Map, L: typeof Leaflet) =>
    points.length ? map.fitBounds(L.latLngBounds(points.map((p) => [p.lat, p.lon])), { padding: [32, 32], maxZoom: 5 }) : map.fitBounds(CADRE)

  // Leaflet touche a `window` des l'import : charge cote navigateur seulement.
  useEffect(() => {
    let annule = false
    let map: Leaflet.Map | undefined
    import("leaflet").then((L) => {
      if (annule || !conteneur.current) return
      map = L.map(conteneur.current, { zoomControl: false, attributionControl: false, maxBounds: MONDE, maxBoundsViscosity: 1, zoomSnap: 0.5 })
      L.control.attribution({ prefix: false }).addTo(map)
      // Pas de vide sur les cotes : la carte couvre toujours la largeur du cadre.
      const plancher = () => map!.setMinZoom(Math.max(1, map!.getBoundsZoom(MONDE, true)))
      map.on("resize", plancher)
      plancher()
      const fonds: Record<Vue, Leaflet.Layer> = {
        simple: L.layerGroup([
          L.imageOverlay("/monde-mercator-clair.svg", CADRE, { className: "dark:hidden" }),
          L.imageOverlay("/monde-mercator-sombre.svg", CADRE, { className: "hidden dark:block" }),
        ]),
        plan: L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
          maxZoom: 19,
          className: "tuiles-plan",
          attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
        }),
        satellite: L.layerGroup([
          L.tileLayer(`${ESRI}/World_Imagery/MapServer/tile/{z}/{y}/{x}`, {
            maxZoom: 18,
            attribution: "&copy; Esri, Maxar, Earthstar Geographics",
          }),
          L.tileLayer(`${ESRI}/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}`, { maxZoom: 18 }),
        ]),
      }
      setCarte({ L, map, fonds, points: L.layerGroup().addTo(map) })
    })
    return () => {
      annule = true
      map?.remove()
      setCarte(null)
    }
  }, [])

  useEffect(() => {
    if (!carte) return
    const { map, fonds } = carte
    for (const v of VUES) if (v !== vue) fonds[v].remove()
    fonds[vue].addTo(map)
    map.setMaxZoom(vue === "simple" ? 6 : 18)
  }, [carte, vue])

  // Premier cadrage sur les lieux ; les filtres changent les points, pas la vue.
  useEffect(() => {
    if (carte) ensemble(carte.map, carte.L)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [carte])

  useEffect(() => {
    if (!carte) return
    const { L, points: calque } = carte
    calque.clearLayers()
    pastilles.current.clear()
    tries.forEach((p, rang) => {
      const taille = Math.round(12 + 28 * Math.sqrt(p.total / max))
      const nom = f(c.point, { lieu: p.lieu, n: p.total, u: p.urgentes })
      const marqueur = L.marker([p.lat, p.lon], {
        keyboard: true,
        title: nom,
        zIndexOffset: rang * 1000,
        icon: L.divIcon({
          className: "rounded-full outline-none focus-visible:ring-3 focus-visible:ring-ring",
          iconSize: [taille, taille],
          html:
            (pressants.has(p.lieu) ? '<span class="onde absolute inset-0 rounded-full bg-urgent/40"></span>' : "") +
            '<span data-pastille></span>',
        }),
      })
      // Leaflet 1.9 ne transforme pas Entree en clic : le clavier est gere ici.
      marqueur
        .on("click", () => setChoisi(p))
        .on("keydown", (e) => {
          const ev = (e as Leaflet.LeafletKeyboardEvent).originalEvent
          if (ev.key !== "Enter" && ev.key !== " ") return
          ev.preventDefault()
          setChoisi(p)
        })
        .addTo(calque)
      const el = marqueur.getElement()
      el?.setAttribute("role", "button")
      el?.setAttribute("aria-label", nom)
      const pastille = el?.querySelector("[data-pastille]")
      if (pastille) pastilles.current.set(p.lieu, pastille)
    })
  }, [carte, tries, pressants, max, c.point])

  // Le choix change la couleur sans recreer les points : le focus clavier reste en place.
  useEffect(() => {
    for (const p of tries) {
      const pastille = pastilles.current.get(p.lieu)
      if (pastille) pastille.className = `${PASTILLE} ${teinte(p, choisi?.lieu === p.lieu)}`
    }
  }, [carte, tries, pressants, max, c.point, choisi])

  const lienOffres = (lieu: string) => {
    const p = new URLSearchParams(parametres)
    p.set("lieu", lieu)
    return `/offres?${p}`
  }

  return (
    <div className="grid grid-cols-1 items-start gap-4 lg:grid-cols-[minmax(0,1fr)_20rem]">
      <div className="relative overflow-hidden rounded-[26px] verre-carte ">
        <div
          ref={conteneur}
          role="region"
          aria-label={c.aria}
          className="isolate aspect-[4/3] w-full bg-transparent! font-sans! sm:aspect-[2/1]"
        />
        <div role="group" aria-label={c.vues} className="absolute top-2 start-2 flex rounded-full verre-carte p-1 backdrop-blur sm:top-3 sm:start-3">
          {VUES.map((v) => (
            <button
              key={v}
              type="button"
              aria-pressed={vue === v}
              onClick={() => setVue(v)}
              className={cn(
                "h-8 rounded-full px-3 text-xs font-medium transition-colors",
                vue === v ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground",
              )}
            >
              {{ simple: c.vueSimple, plan: c.vuePlan, satellite: c.vueSatellite }[v]}
            </button>
          ))}
        </div>
        <div className="absolute top-2 end-2 flex flex-col gap-1.5 sm:top-3 sm:end-3">
          <Button size="icon" variant="secondary" className="bg-card/85 backdrop-blur hover:bg-card" aria-label={c.zoomer} onClick={() => carte?.map.zoomIn()}>
            <PlusIcon />
          </Button>
          <Button size="icon" variant="secondary" className="bg-card/85 backdrop-blur hover:bg-card" aria-label={c.dezoomer} onClick={() => carte?.map.zoomOut()}>
            <MinusIcon />
          </Button>
          <Button size="icon" variant="secondary" className="bg-card/85 backdrop-blur hover:bg-card" aria-label={c.ensemble} onClick={() => carte && ensemble(carte.map, carte.L)}>
            <RotateCcwIcon />
          </Button>
        </div>
        {/* Sur telephone la carte est basse : la legende passe dessous au lieu de la masquer. */}
        <div className="flex flex-wrap items-center gap-x-3 gap-y-1 border-t px-4 py-2.5 text-xs text-muted-foreground sm:absolute sm:bottom-3 sm:start-3 sm:rounded-full sm:verre-carte sm:px-3.5 sm:py-1.5 sm:backdrop-blur">
          <span className="flex items-center gap-1.5">
            <span className="size-2.5 rounded-full bg-ambre" /> {c.legendeTaille}
          </span>
          <span className="flex items-center gap-1.5">
            <span className="size-2.5 rounded-full bg-urgent/60" /> {c.legendeHalo}
          </span>
        </div>
      </div>

      <AnimatePresence mode="wait">
        {choisi ? (
          <motion.aside
            key={choisi.lieu}
            initial={{ opacity: 0, x: 16 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 16 }}
            transition={{ type: "spring", stiffness: 380, damping: 32 }}
            className="flex flex-col rounded-[26px] verre-carte p-5 "
            aria-live="polite"
          >
            <div className="flex items-start justify-between gap-2">
              <h3 className="text-xl font-normal">{choisi.lieu}</h3>
              <Button size="icon-sm" variant="ghost" aria-label={d.commun.fermer} onClick={() => setChoisi(null)}>
                <XIcon />
              </Button>
            </div>
            <div className="mt-4 grid grid-cols-3 gap-2 text-center">
              {[
                { n: choisi.total, l: c.offres },
                { n: choisi.marches, l: c.marches },
                { n: choisi.emplois, l: c.postes },
              ].map(({ n, l }) => (
                <div key={l} className="rounded-2xl bg-muted py-3">
                  <p className="text-2xl font-light tabular-nums">{fr.format(n)}</p>
                  <p className="text-xs text-muted-foreground">{l}</p>
                </div>
              ))}
            </div>
            {choisi.urgentes > 0 && (
              <p className="mt-3 flex items-center gap-2 text-sm text-urgent">
                <span className="size-2 rounded-full bg-urgent battement" /> {f(c.urgentes, { n: fr.format(choisi.urgentes) })}
              </p>
            )}
            {!!choisi.exemples?.length && (
              <ul className="mt-4 grid gap-1 text-sm">
                {choisi.exemples.slice(0, 5).map((o) => (
                  <li key={o.id}>
                    <Link href={lienOffre(o.id)} className="line-clamp-2 rounded-xl px-2 py-1.5 hover:bg-muted">
                      {o.titre}
                    </Link>
                  </li>
                ))}
              </ul>
            )}
            <Button
              nativeButton={false}
              size="lg"
              className="mt-auto pt-0"
              render={<Link href={connecte ? lienOffres(choisi.lieu) : "/inscription"} />}
            >
              {connecte ? f(c.voirOffres, { n: fr.format(choisi.total) }) : c.creerPourVoir} <ArrowRightIcon className="rtl:rotate-180" />
            </Button>
          </motion.aside>
        ) : (
          <motion.aside
            key="aide"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="rounded-[26px] verre-carte p-5 "
          >
            <h3 className="font-medium">{c.actifs}</h3>
            <p className="mt-1 text-sm text-muted-foreground">{c.cliquez}</p>
            <ol className="mt-4 grid gap-1">
              {tries.slice(0, 8).map((p) => (
                <li key={p.lieu}>
                  <button
                    type="button"
                    onClick={() => setChoisi(p)}
                    className="flex w-full items-center justify-between gap-3 rounded-xl px-2.5 py-2 text-start text-sm hover:bg-muted"
                  >
                    <span className="truncate">{p.lieu}</span>
                    <span className="text-muted-foreground tabular-nums">{fr.format(p.total)}</span>
                  </button>
                </li>
              ))}
            </ol>
          </motion.aside>
        )}
      </AnimatePresence>
    </div>
  )
}
