import type { Metadata } from "next"
import { cookies } from "next/headers"
import { lang } from "next/root-params"

import { DICOS, type Dico } from "@/lib/i18n"
import { COOKIE_LANGUE, LANGUE_DEFAUT, adresse, adresses, estLangue, type Langue } from "@/lib/i18n/langues"

/** La langue de la requete : le segment [lang] de l'URL (pose par proxy.ts). */
export async function langue(): Promise<Langue> {
  const l = await lang()
  return estLangue(l) ? l : LANGUE_DEFAUT
}

export async function dico() {
  return DICOS[await langue()]
}

/** Dans une Server Action, le segment [lang] n'est pas lisible : le cookie pose par le proxy l'est. */
export async function dicoAction() {
  const c = (await cookies()).get(COOKIE_LANGUE)?.value
  return DICOS[estLangue(c) ? c : LANGUE_DEFAUT]
}

/** Adresse canonique et versions dans chaque langue d'une page publique. */
export async function versions(chemin: string): Promise<Metadata["alternates"]> {
  return { canonical: adresse(await langue(), chemin), languages: adresses(chemin) }
}

/** generateMetadata d'une page : son titre d'onglet dans la langue de la page. Une page publique
 *  donne son chemin (adresse canonique, hreflang) ; les autres restent hors des moteurs de recherche. */
export function titre(cle: keyof Dico["titres"], chemin?: string) {
  return async (): Promise<Metadata> => ({
    title: (await dico()).titres[cle],
    ...(chemin ? { alternates: await versions(chemin) } : { robots: { index: false } }),
  })
}
