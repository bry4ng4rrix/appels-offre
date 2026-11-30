"use client"

import { useRouter } from "next/navigation"
import { useEffect } from "react"

/** Recharge la page (donnees serveur) a intervalle, tant que le paiement est en attente. */
export function Actualiser({ toutesLes = 4000, max = 45 }: { toutesLes?: number; max?: number }) {
  const router = useRouter()
  useEffect(() => {
    let n = 0
    const minuteur = setInterval(() => (++n > max ? clearInterval(minuteur) : router.refresh()), toutesLes)
    return () => clearInterval(minuteur)
  }, [router, toutesLes, max])
  return null
}
