"use server"

import { cookies, headers } from "next/headers"
import { redirect } from "next/navigation"

import { API_URL, COOKIE_JETON, ErreurApi, api, clientGoogle, jetonCourant } from "@/lib/api/serveur"
import type { Paiement, Resultat } from "@/lib/api/types"
import { executer, texte } from "@/lib/actions/outils"
import type { Dico } from "@/lib/i18n"
import { dicoAction } from "@/lib/i18n/serveur"

const ALLAUTH = `${API_URL}/_allauth/app/v1`
const DUREE_COOKIE = 60 * 60 * 24 * 30

type ReponseAllauth = {
  status: number
  errors?: { message: string; code?: string; param?: string }[]
  meta?: { session_token?: string; is_authenticated?: boolean }
  data?: { flows?: { id: string; is_pending?: boolean }[] }
}

async function allauth(chemin: string, methode: string, corps?: object, jeton?: string, origine?: Record<string, string>) {
  const entetes: Record<string, string> = { "Content-Type": "application/json", Accept: "application/json", ...origine }
  if (jeton) entetes["X-Session-Token"] = jeton
  try {
    const r = await fetch(ALLAUTH + chemin, {
      method: methode,
      headers: entetes,
      body: corps ? JSON.stringify(corps) : undefined,
      cache: "no-store",
    })
    return (await r.json().catch(() => ({ status: r.status }))) as ReponseAllauth
  } catch {
    throw new ErreurApi(503, (await dicoAction()).erreurs.serveur)
  }
}

/** Les erreurs d'allauth ({message, param}) au format des formulaires de l'app. */
function enResultat(d: Dico, r: ReponseAllauth, defaut: string): Resultat {
  const champs: Record<string, string[]> = {}
  let generale: string | undefined
  // Les messages d'allauth sont en francais : ceux dont le code est connu sont traduits.
  const traduits = d.allauth as Record<string, string>
  for (const e of r.errors ?? []) {
    const message = (e.code && traduits[e.code]) || e.message
    if (e.param) (champs[e.param] ??= []).push(message)
    else generale ??= message
  }
  if (r.status === 401 && r.data?.flows?.some((f) => f.id === "verify_email" && f.is_pending))
    generale = d.entree.emailConfirmation
  return { ok: false, erreur: generale ?? (Object.keys(champs).length ? d.entree.verifierChamps : defaut), champs }
}

async function ouvrirSession(jeton: string) {
  const https = (await headers()).get("x-forwarded-proto") === "https"
  ;(await cookies()).set(COOKIE_JETON, jeton, {
    httpOnly: true,
    sameSite: "lax",
    secure: https,
    path: "/",
    maxAge: DUREE_COOKIE,
  })
}

/** Seules les adresses internes sont suivies apres connexion (pas de redirection ouverte). */
function destination(suivant: string) {
  return suivant.startsWith("/") && !suivant.startsWith("//") ? suivant : "/pour-vous"
}

export async function connexion(_: Resultat | null, f: FormData): Promise<Resultat> {
  const d = await dicoAction()
  const r = await allauth("/auth/login", "POST", { email: texte(f, "email"), password: String(f.get("password") ?? "") })
  if (r.status !== 200 || !r.meta?.session_token) return enResultat(d, r, d.entree.erreurConnexion)
  await ouvrirSession(r.meta.session_token)
  redirect(destination(texte(f, "suivant")))
}

/** Django refuse un 2e compte depuis le meme appareil, et l'essai gratuit a une IP deja vue.
 *  nginx (deploiement/nginx-offre.conf) ecrase le x-forwarded-for envoye par le client. */
async function origineVisiteur() {
  return {
    "X-Appareil": (await cookies()).get("lc_appareil")?.value ?? "",
    "X-Client-Ip": (await headers()).get("x-forwarded-for")?.split(",")[0]?.trim() ?? "",
  }
}

/** Bouton Google : le jeton d'identite signe par Google, verifie par Django (allauth). Un compte au
 *  meme email verifie est relie ; sinon un compte est cree (un par appareil). */
export async function connexionGoogle(suivant: string, idToken: string): Promise<Resultat> {
  const d = await dicoAction()
  const clientId = await clientGoogle()
  if (!clientId) return { ok: false, erreur: d.entree.erreurGoogle }
  const r = await allauth(
    "/auth/provider/token",
    "POST",
    { provider: "google", process: "login", token: { client_id: clientId, id_token: idToken } },
    undefined,
    await origineVisiteur(),
  )
  if (r.status === 403) return { ok: false, erreur: d.allauth.appareil_deja_utilise }
  if (r.status !== 200 || !r.meta?.session_token) return enResultat(d, r, d.entree.erreurGoogle)
  await ouvrirSession(r.meta.session_token)
  redirect(destination(suivant))
}

export async function inscription(_: Resultat | null, f: FormData): Promise<Resultat> {
  const d = await dicoAction()
  const motDePasse = String(f.get("password") ?? "")
  if (motDePasse !== String(f.get("password2") ?? ""))
    return { ok: false, erreur: d.mdp.differents, champs: { password2: [d.mdp.differents] } }
  const r = await allauth("/auth/signup", "POST", { email: texte(f, "email"), password: motDePasse }, undefined, await origineVisiteur())
  // Verification obligatoire : compte cree, l'adresse se confirme par le lien de l'email.
  if (r.status === 401 && r.data?.flows?.some((x) => x.id === "verify_email" && x.is_pending))
    return { ok: true, message: d.entree.emailConfirmation }
  if (r.status !== 200 || !r.meta?.session_token) return enResultat(d, r, d.entree.erreurInscription)
  await ouvrirSession(r.meta.session_token)
  redirect("/profil?bienvenue=1")
}

export async function deconnexion() {
  const jeton = await jetonCourant()
  if (jeton) await allauth("/auth/session", "DELETE", undefined, jeton).catch(() => null)
  ;(await cookies()).delete(COOKIE_JETON)
  redirect("/")
}

export async function motDePasseOublie(_: Resultat | null, f: FormData): Promise<Resultat> {
  const d = await dicoAction()
  const r = await allauth("/auth/password/request", "POST", { email: texte(f, "email") })
  if (r.status !== 200) return enResultat(d, r, d.entree.envoiImpossible)
  return { ok: true, message: d.entree.resetEnvoye }
}

/** Lien de l'email de confirmation (HEADLESS_FRONTEND_URLS) : la cle confirme l'adresse.
 *  Un clic est exige (pas a l'ouverture de la page) : un antivirus qui suit le lien ne confirme rien. */
export async function confirmerEmail(cle: string): Promise<Resultat> {
  const d = await dicoAction()
  const r = await allauth("/auth/email/verify", "POST", { key: cle })
  if (r.status === 200 && r.meta?.session_token) {
    await ouvrirSession(r.meta.session_token)
    redirect("/profil?bienvenue=1")
  }
  // 401 : adresse confirmee, la connexion reste a faire.
  if (r.status !== 200 && r.status !== 401) return enResultat(d, r, d.entree.lienIncomplet)
  return { ok: true, message: d.entree.verifierFait }
}

/** Lien de l'email « mot de passe oublie » (HEADLESS_FRONTEND_URLS) : la cle et le nouveau mot de passe. */
export async function nouveauMotDePasse(cle: string, _: Resultat | null, f: FormData): Promise<Resultat> {
  const d = await dicoAction()
  const motDePasse = String(f.get("password") ?? "")
  if (motDePasse !== String(f.get("password2") ?? ""))
    return { ok: false, erreur: d.mdp.differents, champs: { password2: [d.mdp.differents] } }
  const r = await allauth("/auth/password/reset", "POST", { key: cle, password: motDePasse })
  // 200 : change et connecte ; 401 : change, la connexion reste a faire. Les deux reussissent.
  if (r.status !== 200 && r.status !== 401) return enResultat(d, r, d.entree.lienIncomplet)
  return { ok: true, message: d.entree.nouveauFait }
}

export async function changerMotDePasse(_: Resultat | null, f: FormData): Promise<Resultat> {
  const d = await dicoAction()
  const nouveau = String(f.get("new_password") ?? "")
  if (nouveau !== String(f.get("new_password2") ?? ""))
    return { ok: false, erreur: d.mdp.differents, champs: { new_password2: [d.mdp.differents] } }
  const r = await allauth(
    "/account/password/change",
    "POST",
    { current_password: String(f.get("current_password") ?? ""), new_password: nouveau },
    await jetonCourant(),
  )
  if (r.status !== 200) return enResultat(d, r, d.mdp.refuse)
  return { ok: true, message: d.mdp.change }
}

/** Lien de paiement Papi du plan (MVola, Orange Money, Airtel Money, carte) : le client y est redirige. */
export async function payerPlan(plan: number) {
  return executer(() => api<Paiement>("/api/v1/paiements/", { methode: "POST", corps: { plan } }))
}

/** Plan demande depuis la page Abonnement. */
export async function demanderPlan(plan: number) {
  return executer(() => api<{ message: string }>("/api/v1/abonnements/", { methode: "POST", corps: { plan } }), (d) => d.message)
}
