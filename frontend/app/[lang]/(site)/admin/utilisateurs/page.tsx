import { SearchIcon } from "lucide-react"
import Form from "next/form"
import { Suspense } from "react"

import { ActionsUtilisateur } from "@/components/admin/utilisateurs"
import { Panneau } from "@/components/app/coque"
import { EnTetePage, Pagination, Vide, aplatir, avecParams } from "@/components/app/page"
import { Statut, type TonStatut } from "@/components/app/statut"
import { Onglets } from "@/components/offres/onglets"
import { Input } from "@/components/ui/input"
import { Skeleton } from "@/components/ui/skeleton"
import { api } from "@/lib/api/serveur"
import type { PageUtilisateurs, UtilisateurAdmin } from "@/lib/api/types"
import { formateurs } from "@/lib/format"
import { f } from "@/lib/i18n"
import { dico, titre } from "@/lib/i18n/serveur"

export const generateMetadata = titre("utilisateurs")

const ONGLETS = [
  { code: "", cle: "ongletTous" },
  { code: "actifs", cle: "ongletActifs" },
  { code: "suspendus", cle: "ongletSuspendus" },
] as const

export default function PageUtilisateursAdmin({ searchParams }: PageProps<"/[lang]/admin/utilisateurs">) {
  return (
    <Suspense fallback={<Skeleton className="h-[30rem] w-full rounded-[30px]" />}>
      <Utilisateurs searchParams={searchParams} />
    </Suspense>
  )
}

async function Utilisateurs({ searchParams }: Pick<PageProps<"/[lang]/admin/utilisateurs">, "searchParams">) {
  const sp = aplatir(await searchParams)
  const statut = sp.statut ?? ""
  const [p, d] = await Promise.all([
    api<PageUtilisateurs>("/api/v1/admin/utilisateurs/", { query: { q: sp.q, statut: statut || undefined, page: sp.page } }),
    dico(),
  ])
  const { date, entier } = formateurs(d.locale)
  const a = d.adminUtilisateurs
  const jour = new Date(new Date().toDateString()).getTime()

  /** L'etat du compte en une pastille : suspendu, admin, abonne (et quand ca expire) ou essai. */
  function etat(u: UtilisateurAdmin): { ton: TonStatut; texte: string } {
    if (!u.actif) return { ton: "erreur", texte: a.suspendu }
    if (u.admin) return { ton: "neutre", texte: a.admin }
    if (u.abonnement) {
      const fin = u.abonnement.fin
      if (!fin) return { ton: "succes", texte: f(a.abonneLot, { plan: u.abonnement.plan.nom, n: u.abonnement.emails_restants }) }
      const jours = Math.round((new Date(fin).getTime() - jour) / 86_400_000)
      return { ton: "succes", texte: f(a.abonneJusquA, { plan: u.abonnement.plan.nom, n: jours, date: date(fin) }) }
    }
    return u.emails.gratuits > 0
      ? { ton: "attente", texte: f(a.essai, { n: u.emails.gratuits }) }
      : { ton: "neutre", texte: a.essaiFini }
  }

  return (
    <div className="min-w-0">
      <Onglets
        actif={statut}
        onglets={ONGLETS.map((o) => ({
          libelle: a[o.cle],
          href: avecParams("/admin/utilisateurs", { q: sp.q }, { statut: o.code || undefined }),
          code: o.code,
          nombre: o.code === statut ? p.total : undefined,
        }))}
      />
      <Panneau>
        <EnTetePage titre={f(a.comptes, { n: entier(p.total) })}>{a.texte}</EnTetePage>
        <Form action="/admin/utilisateurs" className="relative mt-6 max-w-md">
          {statut && <input type="hidden" name="statut" value={statut} />}
          <SearchIcon className="pointer-events-none absolute start-3.5 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" aria-hidden />
          <Input name="q" type="search" defaultValue={sp.q} placeholder={a.rechercher} aria-label={a.rechercher} className="h-11 ps-10" />
        </Form>
        {p.resultats.length === 0 ? (
          <Vide titre={a.aucun} />
        ) : (
          <ul className="mt-6 grid gap-2">
            {p.resultats.map((u) => {
              const e = etat(u)
              return (
                <li key={u.id} className="grid gap-4 rounded-[22px] verre-carte p-4 md:grid-cols-[1.4fr_1fr_1.2fr_auto] md:items-center">
                  <div className="flex min-w-0 items-center gap-3">
                    <span className="grid size-10 shrink-0 place-items-center rounded-full bg-ambre text-sm font-medium text-ambre-foreground">
                      {u.email.charAt(0).toUpperCase()}
                    </span>
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium">{u.email}</p>
                      {u.nom && <p className="truncate text-xs text-muted-foreground">{u.nom}</p>}
                    </div>
                  </div>
                  <div className="text-xs text-muted-foreground">
                    <p>{f(a.inscritLe, { date: date(u.inscrit_le) })}</p>
                    <p>{u.derniere_connexion ? f(a.vuLe, { date: date(u.derniere_connexion) }) : a.jamaisVu}</p>
                  </div>
                  <div>
                    <Statut ton={e.ton}>{e.texte}</Statut>
                  </div>
                  {u.admin ? <span /> : <ActionsUtilisateur id={u.id} email={u.email} actif={u.actif} />}
                </li>
              )
            })}
          </ul>
        )}
        <Pagination
          page={p.page}
          pages={p.pages}
          total={p.total}
          parPage={p.par_page}
          href={(n) => avecParams("/admin/utilisateurs", { q: sp.q, statut: statut || undefined }, { page: n })}
        />
      </Panneau>
    </div>
  )
}
