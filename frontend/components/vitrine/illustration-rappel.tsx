/** « Ne laissez plus passer une date limite » : la date limite s'entoure au calendrier, le reveil
 *  sonne, l'email d'alerte arrive sur le telephone. Meme dessin que les scenes des secteurs ;
 *  animations sc-* et eq-tete de globals.css. */
export function IllustrationRappel({ className }: { className?: string }) {
  const encre = "#132228"
  const papier = "#f5eed2"
  const cases = [24, 42, 60, 78, 96].flatMap((x, col) => [74, 92, 110, 128].map((y, ligne) => ({ x, y, passe: ligne * 5 + col < 8 })))
  return (
    <svg className={className} viewBox="0 0 240 220" aria-hidden>
      <rect x="0" y="206" width="240" height="2" className="fill-muted-foreground/30" />

      {/* Calendrier : les jours passes sont fonces, la date limite s'entoure */}
      <rect x="14" y="40" width="104" height="110" rx="8" fill={papier} />
      <rect x="14" y="40" width="104" height="24" rx="8" fill="var(--urgent)" />
      <rect x="14" y="52" width="104" height="12" fill="var(--urgent)" />
      <rect x="48" y="48" width="38" height="6" rx="3" fill={papier} opacity=".85" />
      <rect x="36" y="32" width="6" height="16" rx="3" fill="#57534e" />
      <rect x="90" y="32" width="6" height="16" rx="3" fill="#57534e" />
      {cases.map((c) => (
        <rect key={`${c.x}-${c.y}`} x={c.x} y={c.y} width="14" height="12" rx="3" fill={encre} opacity={c.passe ? 0.3 : 0.12} />
      ))}
      <rect x="78" y="92" width="14" height="12" rx="3" fill="var(--urgent)" opacity=".45" />
      <ellipse className="sc-trace" pathLength={100} cx="85" cy="98" rx="13" ry="11" fill="none" stroke="var(--ambre)" strokeWidth="2.6" strokeLinecap="round" />

      {/* Reveil qui sonne */}
      <path className="sc-tinte" d="M17 170q-4 7 0 14M63 170q4 7 0 14" fill="none" stroke="var(--ambre)" strokeWidth="1.8" strokeLinecap="round" />
      <g className="sc-sonne">
        <circle cx="29" cy="170" r="6" className="fill-ambre" />
        <circle cx="51" cy="170" r="6" className="fill-ambre" />
        <path d="M30 199l-4 7M50 199l4 7" stroke="var(--ambre)" strokeWidth="3" strokeLinecap="round" />
        <circle cx="40" cy="186" r="16" className="fill-ambre" />
        <circle cx="40" cy="186" r="12" fill={papier} />
        <path d="M40 186v-7M40 186l5 3" stroke={encre} strokeWidth="1.8" strokeLinecap="round" />
      </g>

      {/* Personne, le telephone en main */}
      <rect x="186" y="160" width="9" height="46" rx="4" fill="#57534e" />
      <rect x="198" y="160" width="9" height="46" rx="4" fill="#57534e" />
      <ellipse cx="190" cy="206" rx="8" ry="3.5" className="fill-foreground/70" />
      <ellipse cx="203" cy="206" rx="8" ry="3.5" className="fill-foreground/70" />
      <path d="M180 118q16-10 32 0l2 46h-36Z" fill="#34d399" />
      <rect x="192" y="100" width="8" height="10" rx="3" fill="#8d5524" />
      <g className="eq-tete">
        <circle cx="196" cy="92" r="11" fill="#8d5524" />
        <path d="M185 90a11 11 0 0 1 22 0q-5-5-11-4.5T185 90Z" fill="#2b1d14" />
        <circle cx="190" cy="94" r="1.4" fill="#18181b" />
      </g>
      <path d="M208 122q4 18 2 34" fill="none" stroke="#34d399" strokeWidth="9" strokeLinecap="round" />
      <circle cx="210" cy="158" r="4.5" fill="#8d5524" />
      <rect x="156" y="122" width="14" height="24" rx="2.5" fill={encre} />
      <rect x="158" y="125" width="10" height="17" rx="1" fill="#1d3a3f" />
      <rect x="159.5" y="130" width="7" height="5" rx="1" className="fill-ambre" />
      <circle className="sc-coeur" cx="169" cy="123" r="3.2" fill="var(--urgent)" />
      <path d="M185 122q-10 14-16 22" fill="none" stroke="#34d399" strokeWidth="9" strokeLinecap="round" />
      <circle cx="168" cy="143" r="4.5" fill="#8d5524" />

      {/* La notification de l'email d'alerte */}
      <g className="sc-bulle">
        <rect x="124" y="66" width="54" height="34" rx="10" fill={papier} />
        <path d="M156 99l8 14 4-14Z" fill={papier} />
        <rect x="131" y="76" width="18" height="13" rx="2" className="fill-ambre" />
        <path d="M131 77l9 7 9-7" fill="none" stroke={encre} strokeWidth="1.4" strokeLinejoin="round" />
        <rect x="153" y="77" width="18" height="4" rx="2" fill={encre} opacity=".5" />
        <rect x="153" y="85" width="12" height="4" rx="2" fill={encre} opacity=".3" />
      </g>
    </svg>
  )
}
