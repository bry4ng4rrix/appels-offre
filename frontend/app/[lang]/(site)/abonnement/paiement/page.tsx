import { CircleCheckIcon, CircleXIcon, ExternalLinkIcon } from "lucide-react"
import Link from "next/link"
import { notFound, redirect } from "next/navigation"
import { Suspense } from "react"

import { Actualiser } from "@/components/abonnement/actualiser"
import { Panneau } from "@/components/app/coque"
import { Conversion } from "@/components/app/publicite"
import { aplatir } from "@/components/app/page"
import { Button } from "@/components/ui/button"
import { Skeleton } from "@/components/ui/skeleton"
import { Spinner } from "@/components/ui/spinner"
import { ErreurApi, api } from "@/lib/api/serveur"
import type { Paiement } from "@/lib/api/types"
import { formateurs } from "@/lib/format"
import { f } from "@/lib/i18n"
import { dico, titre } from "@/lib/i18n/serveur"

export const generateMetadata = titre("abonnement")

/** Retour de la page de paiement Papi (successUrl et failureUrl) : ?ref=<reference>. */
export default function PagePaiement({ searchParams }: PageProps<"/[lang]/abonnement/paiement">) {
  return (
    <Suspense fallback={<Skeleton className="h-80 w-full rounded-2xl" />}>
      <Retour searchParams={searchParams} />
    </Suspense>
  )
}

async function Retour({ searchParams }: Pick<PageProps<"/[lang]/abonnement/paiement">, "searchParams">) {
  const ref = aplatir(await searchParams).ref
  if (!ref) redirect("/abonnement")
  const [p, d] = await Promise.all([
    api<Paiement>(`/api/v1/paiements/${encodeURIComponent(ref)}/`).catch((e) => {
      if (e instanceof ErreurApi && e.statut === 404) notFound()
      throw e
    }),
    dico(),
  ])
  const t = d.paiement
  const { ariary, dateEtHeure } = formateurs(d.locale)
  const moyen = { MVOLA: "MVola", ORANGE_MONEY: "Orange Money", AIRTEL_MONEY: "Airtel Money", BRED: t.carte }[p.methode] ?? p.methode

  return (
    <Panneau>
      <div className="mx-auto flex max-w-xl flex-col items-center py-8 text-center" aria-live="polite">
        {p.statut === "attente" ? (
          <Spinner className="size-12 text-marque" />
        ) : p.statut === "paye" ? (
          <CircleCheckIcon className="size-14 text-marque" aria-hidden />
        ) : (
          <CircleXIcon className="size-14 text-urgent" aria-hidden />
        )}
        <h2 className="mt-6 text-xl font-medium text-balance sm:text-[1.4rem]">
          {p.statut === "attente" ? t.attente : p.statut === "paye" ? f(t.paye, { plan: p.plan.nom }) : p.statut === "expire" ? t.expire : t.echec}
        </h2>
        <p className="mt-3 text-sm leading-relaxed text-muted-foreground">
          {p.statut === "attente"
            ? t.attenteTexte
            : p.statut === "paye"
              ? f(t.payeTexte, { montant: ariary(p.montant), moyen, date: dateEtHeure(p.paye_le) })
              : p.statut === "expire"
                ? t.expireTexte
                : f(t.echecTexte, { ref: p.reference })}
        </p>
        {p.statut === "attente" && p.detail && <p className="mt-3 rounded-2xl bg-muted px-4 py-2 text-sm">{p.detail}</p>}
        <div className="mt-8 flex w-full flex-wrap justify-center gap-2 max-sm:*:grow">
          {p.statut === "attente" && (
            <Button nativeButton={false} size="lg" variant="outline" render={<a href={p.lien} />}>
              {t.reprendre} <ExternalLinkIcon />
            </Button>
          )}
          <Button nativeButton={false} size="lg" variant={p.statut === "attente" ? "ghost" : "default"} render={<Link href="/abonnement" />}>
            {p.statut === "paye" ? t.voirCredits : p.statut === "attente" ? t.retour : t.reessayer}
          </Button>
        </div>
        <p className="mt-6 text-xs text-muted-foreground tabular-nums">{f(t.reference, { ref: p.reference })}</p>
      </div>
      {p.statut === "attente" && <Actualiser />}
      {p.statut === "paye" && <Conversion type="paiement" valeur={Number(p.plan.prix)} transaction={p.reference} />}
    </Panneau>
  )
}
