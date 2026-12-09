export type ImageFond =
  | "hero"
  | "problem"
  | "deadlines"
  | "notifications"
  | "search"
  | "recommendations"
  | "discovery"
  | "security"
  | "centralization"
  | "languages"
  | "pricing"
  | "faq"
  | "cta"

/** Image de fond decorative d'une section (public/images/backgrounds, scripts/generer-fonds.py).
 *  Masque de luminance teinte selon le theme (globals.css, .fond). Le parent est `relative isolate`
 *  et coupe ses debords avec overflow-clip (hidden casserait la parallaxe). */
export function Fond({ image, className = "inset-0" }: { image: ImageFond; className?: string }) {
  return (
    <div
      aria-hidden
      className={`fond pointer-events-none absolute -z-10 ${className}`}
      style={{ "--fond": `url(/images/backgrounds/${image}-bg.webp)` } as React.CSSProperties}
    />
  )
}
