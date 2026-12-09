"use client"

import { useEffect, useRef } from "react"

/** Joue une seule fois les animations « pr-* » de ses enfants (globals.css) quand elle entre
 *  dans l'ecran. Rendu serveur, sans JS, mouvement reduit ou deja visible : rien n'est cache. */
export function Scene({ children, ...props }: React.ComponentProps<"div">) {
  const noeud = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const el = noeud.current
    if (!el || matchMedia("(prefers-reduced-motion: reduce)").matches) return
    if (el.getBoundingClientRect().top < innerHeight) return
    el.dataset.scene = "attente"
    const io = new IntersectionObserver(
      ([e]) => {
        if (!e.isIntersecting) return
        el.dataset.scene = "joue"
        io.disconnect()
      },
      { rootMargin: "0px 0px -15% 0px" },
    )
    io.observe(el)
    return () => io.disconnect()
  }, [])

  return (
    <div ref={noeud} {...props}>
      {children}
    </div>
  )
}
