import Link from "next/link"

import type { Dico } from "@/lib/i18n"

/** « En continuant, vous acceptez : Conditions · Confidentialite », sous un bouton qui engage. */
export function Acceptation({ d, className }: { d: Dico; className?: string }) {
  const lien = "underline underline-offset-4 hover:text-foreground"
  return (
    <p className={`text-center text-xs text-muted-foreground ${className ?? ""}`}>
      {d.nav.accepter}{" "}
      <Link href="/conditions" className={lien}>{d.titres.conditions}</Link>
      {" · "}
      <Link href="/confidentialite" className={lien}>{d.titres.confidentialite}</Link>
    </p>
  )
}
