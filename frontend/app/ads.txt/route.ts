import { reference } from "@/lib/session"

/** /ads.txt exige par AdSense : declare l'editeur saisi dans Parametres > Publicite. */
export async function GET() {
  const client = (await reference().catch(() => null))?.publicite?.adsense_client
  if (!client) return new Response("", { status: 404 })
  // f08c47fec0942fa0 : identifiant fixe de Google dans le registre ads.txt (IAB).
  return new Response(`google.com, ${client.replace(/^ca-/, "")}, DIRECT, f08c47fec0942fa0\n`, {
    headers: { "Content-Type": "text/plain; charset=utf-8" },
  })
}
