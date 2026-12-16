import { Panneau } from "@/components/app/coque"
import { docLegal, type DocLegal } from "@/lib/legal"
import { langue } from "@/lib/i18n/serveur"

/** Une page legale : titre, date de mise a jour, sections. */
export async function PageLegale({ doc }: { doc: DocLegal }) {
  const c = docLegal(doc, await langue())
  return (
    <Panneau>
      <article className="mx-auto max-w-3xl">
        <h2 className="text-2xl font-medium sm:text-3xl">{c.titre}</h2>
        <p className="mt-2 text-sm text-muted-foreground">{c.miseAJour}</p>
        <p className="mt-6 leading-relaxed">{c.intro}</p>
        {c.sections.map((s) => (
          <section key={s.titre} className="mt-8">
            <h3 className="text-lg font-medium">{s.titre}</h3>
            <ul className="mt-3 grid gap-2 leading-relaxed text-muted-foreground">
              {s.texte.map((t) => (
                <li key={t}>{t}</li>
              ))}
            </ul>
          </section>
        ))}
      </article>
    </Panneau>
  )
}
