"use client"

import { useEffect } from "react"

export function InscriptionPwa() {
  useEffect(() => {
    if (!("serviceWorker" in navigator) || process.env.NODE_ENV !== "production") return

    navigator.serviceWorker.register("/service-worker.js").catch(() => {
      // L'installation PWA reste facultative si le navigateur refuse le service worker.
    })
  }, [])

  return null
}
