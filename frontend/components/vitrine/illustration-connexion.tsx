/** Appel final de l'accueil : une personne se connecte. Le curseur remplit l'email et le mot de
 *  passe, clique, le cadenas s'ouvre et l'accueil s'affiche. Animations cx-* (globals.css) ;
 *  en mouvement reduit, le dessin reste complet (connexion reussie). */
export function IllustrationConnexion({ className }: { className?: string }) {
  const encre = "#132228"
  const papier = "#f5eed2"
  const cadre = "#1d3a3f"
  const peau = "#8d5524"
  const chemise = "#34d399"
  return (
    <svg className={className} viewBox="0 0 280 210" aria-hidden>
      <rect x="6" y="198" width="268" height="2" fill="currentColor" opacity=".2" />

      {/* Bureau et ecran */}
      <rect x="22" y="157" width="6" height="41" fill="#57534e" />
      <rect x="170" y="157" width="6" height="41" fill="#57534e" />
      <rect x="10" y="150" width="178" height="7" rx="3.5" fill="#57534e" />
      <rect x="90" y="132" width="18" height="12" fill={cadre} />
      <rect x="74" y="144" width="50" height="6" rx="3" fill={cadre} />
      <rect x="20" y="18" width="158" height="116" rx="10" fill={cadre} stroke="currentColor" strokeOpacity=".15" />
      <rect x="26" y="24" width="146" height="104" rx="6" fill={papier} />

      {/* Cadenas : il s'ouvre a la connexion */}
      <path className="cx-cadenas" d="M95 39v-4a4 4 0 0 1 8 0v4" fill="none" stroke={encre} strokeWidth="2" strokeLinecap="round" />
      <rect x="92" y="38" width="14" height="11" rx="2.5" fill="var(--ambre)" />
      <circle cx="99" cy="43.5" r="1.6" fill={encre} />

      {/* Email : le texte se tape */}
      <rect x="42" y="60" width="114" height="15" rx="4" fill="#fffdf6" stroke={encre} strokeOpacity=".15" />
      <rect x="47" y="64.5" width="8" height="6" rx="1" fill="none" stroke={encre} strokeOpacity=".5" />
      <path d="M47 65.5l4 2.8 4-2.8" fill="none" stroke={encre} strokeOpacity=".5" strokeWidth=".9" />
      <rect className="cx-ecrit" x="60" y="65.8" width="58" height="3.5" rx="1.75" fill={encre} opacity=".55" />

      {/* Mot de passe : les points arrivent un par un (decalage negatif : pas d'etat d'attente) */}
      <rect x="42" y="81" width="114" height="15" rx="4" fill="#fffdf6" stroke={encre} strokeOpacity=".15" />
      <path d="M49.5 87.5v-1.2a1.5 1.5 0 0 1 3 0v1.2" fill="none" stroke={encre} strokeOpacity=".5" strokeWidth=".9" />
      <rect x="48.5" y="87.5" width="5" height="4" rx="1" fill={encre} opacity=".5" />
      {[0, 1, 2, 3, 4, 5, 6].map((i) => (
        <circle
          key={i}
          className="cx-point"
          style={{ animationDelay: `${(i - 6) * 0.12}s` }}
          cx={62 + i * 7}
          cy="88.5"
          r="1.9"
          fill={encre}
        />
      ))}

      {/* Bouton « Se connecter » : enfonce au clic */}
      <g className="cx-clic">
        <rect x="42" y="103" width="114" height="15" rx="7.5" fill="var(--ambre)" />
        <rect x="82" y="108.8" width="34" height="3.5" rx="1.75" fill={encre} opacity=".7" />
      </g>

      {/* Connexion reussie */}
      <g className="cx-succes">
        <circle cx="168" cy="26" r="11" fill="#2f9e6f" />
        <path d="M163 26.5l3.5 3.5 6.5-7" fill="none" stroke="#fff" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
      </g>
      <g className="cx-carte">
        <rect x="4" y="4" width="72" height="28" rx="8" fill={papier} stroke={encre} strokeOpacity=".12" />
        <circle cx="18" cy="18" r="7" fill="var(--ambre)" />
        <path d="M18 14.5v7M14.5 18h7" stroke={encre} strokeWidth="1.6" strokeLinecap="round" />
        <rect x="30" y="12" width="38" height="4" rx="2" fill={encre} opacity=".6" />
        <rect x="30" y="20" width="26" height="4" rx="2" fill={encre} opacity=".3" />
      </g>

      {/* Curseur : email, mot de passe, puis le bouton */}
      <path
        className="cx-curseur"
        d="M0 0v12l3.2-3 2.6 5.4 2.2-1-2.6-5.4H10Z"
        fill={encre}
        stroke={papier}
        strokeWidth=".9"
        strokeLinejoin="round"
      />

      {/* La personne, qui montre l'ecran */}
      <rect x="212" y="150" width="9" height="48" rx="4" fill="#57534e" />
      <rect x="225" y="150" width="9" height="48" rx="4" fill="#57534e" />
      <ellipse cx="214" cy="198" rx="8" ry="3.5" fill="#2b1d14" />
      <ellipse cx="231" cy="198" rx="8" ry="3.5" fill="#2b1d14" />
      <path d="M238 110q5 18 2 36" fill="none" stroke={chemise} strokeWidth="9" strokeLinecap="round" />
      <circle cx="240" cy="148" r="4.5" fill={peau} />
      <path d="M205 106q17-10 34 0l2 48h-38Z" fill={chemise} />
      <rect x="218" y="90" width="8" height="10" rx="3" fill={peau} />
      <g className="eq-tete">
        <circle cx="222" cy="82" r="12" fill={peau} />
        <path d="M210 80a12 12 0 0 1 24 0q-5-5-12-4.5T210 80Z" fill="#2b1d14" />
        <circle cx="215" cy="84" r="1.4" fill="#18181b" />
      </g>
      <g className="cx-pointe">
        <path d="M208 110Q197 108 190 99" fill="none" stroke={chemise} strokeWidth="9" strokeLinecap="round" />
        <circle cx="188" cy="97" r="4.5" fill={peau} />
      </g>
    </svg>
  )
}
