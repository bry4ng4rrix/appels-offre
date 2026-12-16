/** Pages legales (confidentialite, conditions, mentions). Francais et anglais ; les autres langues
 *  affichent l'anglais. Relire avec un juriste avant toute campagne : ce texte decrit le service tel
 *  qu'il est code (donnees stockees, paiement Papi, emails), il ne remplace pas un conseil. */

/** Identite de l'editeur. Un champ vide n'est pas affiche : a completer avec les vraies valeurs. */
export const EDITEUR = {
  nom: "Label Technology",
  formeJuridique: "", // ex. « SARL au capital de … Ar »
  adresse: "", // siege social
  nif: "",
  stat: "",
  rcs: "",
  directeurPublication: "",
  email: "contact@labeltechnology.mg",
  site: "https://labeltechnology.mg",
}

export const HEBERGEUR = "Contabo GmbH, Aschauer Straße 32a, 81549 München, Allemagne — contabo.com"
export const MISE_A_JOUR = { fr: "16 décembre 2026", en: "December 16, 2026" }

export type DocLegal = "confidentialite" | "conditions" | "mentions"
type Section = { titre: string; texte: string[] }
type Contenu = { titre: string; intro: string; sections: Section[] }

const E = EDITEUR.email

const FR: Record<DocLegal, Contenu> = {
  confidentialite: {
    titre: "Politique de confidentialité",
    intro: `Label Collectes est un service de Label Technology. Cette page explique quelles données nous gardons, pourquoi, combien de temps, et comment exercer vos droits. Pour toute question : ${E}.`,
    sections: [
      {
        titre: "Données que nous collectons",
        texte: [
          "Compte : adresse email, nom si vous le donnez, mot de passe (enregistré chiffré, jamais en clair). Avec « Se connecter avec Google », Google nous transmet votre nom et votre email.",
          "Profil, si vous le remplissez : téléphone, adresse, ville, pays, date de naissance, photo, titre professionnel, description, expérience, niveau d'études, compétences, secteurs, mots-clés, préférences de recherche et CV.",
          "Alertes : jours d'envoi, types d'offres et contenu choisis pour vos emails, offres que vous suivez et leur statut.",
          "Paiements : référence, montant, formule et statut de la transaction. Vos numéros de carte ou de mobile money sont saisis chez Papi.mg, notre prestataire de paiement : nous ne les recevons jamais.",
          "Lutte contre les abus : à l'inscription, une empreinte chiffrée (HMAC) de votre adresse IP et de votre appareil, pour limiter les emails d'essai gratuits à un compte par personne. Nous ne gardons ni l'IP ni l'identifiant d'appareil en clair.",
        ],
      },
      {
        titre: "Pourquoi nous les utilisons",
        texte: [
          "Fournir le service : trier les offres selon votre profil, envoyer les emails d'alertes que vous avez demandés, activer et suivre votre abonnement.",
          "Sécurité et prévention de la fraude : vérification de l'email, empreintes d'inscription, journal des paiements.",
          "Obligations comptables : conservation des paiements.",
          "Nous ne vendons pas vos données. Votre profil et votre CV ne sont jamais transmis à Google ni à aucun annonceur.",
        ],
      },
      {
        titre: "Qui y a accès",
        texte: [
          "Votre CV et votre photo sont privés : seuls vous et les administrateurs de Label Technology peuvent les ouvrir.",
          "Prestataires : Contabo (hébergement du serveur, en Allemagne), Papi.mg (paiement en ligne), notre fournisseur d'envoi d'emails, Google si vous vous connectez avec Google, et Google Ads et AdSense si vous acceptez les cookies publicitaires. Chacun ne reçoit que ce qui lui est nécessaire.",
          "Les résumés d'offres par intelligence artificielle sont produits sur notre propre serveur, à partir du texte des offres : votre profil n'est envoyé à aucun service d'IA extérieur.",
        ],
      },
      {
        titre: "Cookies",
        texte: [
          "Cookies nécessaires, toujours actifs : session de connexion, langue choisie, et un identifiant d'appareil (2 ans) pour la limite des emails d'essai. Le thème clair ou sombre, votre choix sur les cookies et la fermeture du bandeau d'annonce sont retenus dans votre navigateur.",
          "Cookies publicitaires de Google, seulement avec votre accord : Google Ads mesure si nos publicités mènent à une inscription ou à un paiement (montant de la formule, sans vos coordonnées), et AdSense peut afficher des annonces sur les pages publiques. Tant que vous n'avez pas accepté dans le bandeau cookies, aucun script Google n'est chargé.",
          "Vous pouvez changer d'avis à tout moment avec le lien « Cookies » en bas de page. Règles de Google : policies.google.com/technologies/ads.",
        ],
      },
      {
        titre: "Durée de conservation",
        texte: [
          "Compte et profil : tant que le compte existe. Le CV et la photo peuvent être supprimés à tout moment depuis votre profil.",
          "Paiements : la durée exigée par les obligations comptables et fiscales.",
          "Sauvegardes du serveur : 30 jours au plus, chiffrées.",
        ],
      },
      {
        titre: "Vos droits",
        texte: [
          `Conformément à la loi malgache n° 2014-038 sur la protection des données à caractère personnel, vous pouvez accéder à vos données, les corriger, les faire supprimer ou vous opposer à leur traitement. Écrivez à ${E} : nous répondons sous 30 jours.`,
          "Vous pouvez corriger votre profil, arrêter les emails d'alertes et supprimer votre CV vous-même, sans nous écrire. La suppression complète du compte se demande par email.",
          "Vous pouvez aussi saisir la Commission Malagasy de l'Informatique et des Libertés (CMIL).",
        ],
      },
    ],
  },
  conditions: {
    titre: "Conditions d'utilisation et de vente",
    intro: `Ces conditions s'appliquent à toute utilisation de Label Collectes et à tout achat d'une formule. Créer un compte ou payer une formule vaut acceptation. Contact : ${E}.`,
    sections: [
      {
        titre: "Le service",
        texte: [
          "Label Collectes rassemble des appels d'offres et des offres d'emploi publiés par des bailleurs, des agences des Nations unies, des ONG et des portails de marchés publics, et les trie par secteur, pays et date limite.",
          "Chercher, filtrer, lire les fiches et ouvrir les annonces officielles est gratuit. Les formules payantes concernent les emails d'alertes.",
        ],
      },
      {
        titre: "Votre compte",
        texte: [
          "Un compte par personne. Les informations données doivent être exactes et l'email vérifié. Vous êtes responsable de la confidentialité de votre mot de passe.",
          "Quelques emails d'alertes d'essai sont offerts à l'inscription (nombre indiqué sur la page d'accueil), une seule fois par personne et par appareil.",
        ],
      },
      {
        titre: "Formules, prix et paiement",
        texte: [
          "Les formules et leurs prix sont affichés sur la page Abonnement. Les prix sont indiqués en dollars américains et payés en ariary : le montant exact en ariary est affiché sur le bouton de paiement avant de payer.",
          "Le paiement se fait en ligne par Papi.mg (MVola, Orange Money, Airtel Money ou carte bancaire). La formule est activée automatiquement dès que Papi confirme le paiement.",
          "Lot d'emails : un nombre d'emails, sans date limite. Formule mensuelle : un email d'alertes par jour pendant un mois calendaire. Formule annuelle : un email d'alertes par jour pendant un an.",
          "Il n'y a jamais plus d'un email par jour. Un jour sans email (aucune nouvelle offre pour vous, ou jour non choisi dans vos préférences) ne se reporte pas.",
          "Aucun renouvellement automatique : à la fin de la période, rien n'est prélevé ; vous choisissez de reprendre une formule ou non.",
        ],
      },
      {
        titre: "Remboursement",
        texte: [
          "Le service est numérique et commence dès l'activation : une formule activée n'est pas remboursable.",
          `En cas de double paiement, de paiement débité sans activation, ou d'erreur de notre part, écrivez à ${E} dans les 14 jours avec la référence du paiement : le montant concerné est remboursé ou la formule activée.`,
        ],
      },
      {
        titre: "Les offres publiées",
        texte: [
          "Les offres proviennent de sources tierces. Malgré nos contrôles, une offre peut être modifiée, annulée ou mal reprise : seule l'annonce officielle fait foi, vérifiez-la avant de répondre.",
          "Label Technology n'est pas partie aux marchés ou recrutements présentés et ne garantit aucun résultat.",
        ],
      },
      {
        titre: "Usage acceptable",
        texte: [
          "Il est interdit d'aspirer le site de façon automatisée, de revendre ou republier les données en masse, de contourner la limite des emails d'essai ou de perturber le service.",
          "En cas d'abus ou de fraude, un compte peut être suspendu ou supprimé.",
        ],
      },
      {
        titre: "Responsabilité",
        texte: [
          "Nous faisons le nécessaire pour que le service soit disponible et les emails envoyés, sans garantir une disponibilité sans interruption. Notre responsabilité est limitée au montant payé pour la formule en cours.",
        ],
      },
      {
        titre: "Modifications et droit applicable",
        texte: [
          "Ces conditions peuvent évoluer ; la date de mise à jour figure en haut de la page. Une formule déjà payée garde les conditions en vigueur au moment du paiement.",
          "Ces conditions sont régies par le droit malgache. À défaut d'accord amiable, les tribunaux d'Antananarivo sont compétents.",
        ],
      },
    ],
  },
  mentions: {
    titre: "Mentions légales",
    intro: "Informations sur l'éditeur et l'hébergeur du site.",
    sections: [
      { titre: "Éditeur", texte: [] }, // rempli depuis EDITEUR
      { titre: "Hébergement", texte: [HEBERGEUR] },
      {
        titre: "Propriété intellectuelle",
        texte: [
          "La marque Label Collectes, le site et ses textes appartiennent à Label Technology. Les annonces restent la propriété de leurs auteurs ; les liens renvoient vers les publications officielles.",
          "Photos : Unsplash (licence Unsplash).",
        ],
      },
    ],
  },
}

const EN: Record<DocLegal, Contenu> = {
  confidentialite: {
    titre: "Privacy policy",
    intro: `Label Collectes is a service of Label Technology. This page explains what data we keep, why, for how long, and how to exercise your rights. Questions: ${E}.`,
    sections: [
      {
        titre: "Data we collect",
        texte: [
          "Account: email address, name if you give it, password (stored hashed, never in clear text). With “Sign in with Google”, Google sends us your name and email.",
          "Profile, if you fill it in: phone, address, city, country, date of birth, photo, job title, description, experience, education level, skills, sectors, keywords, search preferences and CV.",
          "Alerts: sending days, offer types and content chosen for your emails, offers you follow and their status.",
          "Payments: reference, amount, plan and transaction status. Your card or mobile money numbers are entered at Papi.mg, our payment provider: we never receive them.",
          "Abuse prevention: at sign-up, a hashed fingerprint (HMAC) of your IP address and device, to limit free trial emails to one account per person. We keep neither the IP nor the device identifier in clear text.",
        ],
      },
      {
        titre: "Why we use it",
        texte: [
          "To provide the service: sort offers for your profile, send the alert emails you asked for, activate and follow your subscription.",
          "Security and fraud prevention: email verification, sign-up fingerprints, payment log.",
          "Accounting obligations: keeping payment records.",
          "We do not sell your data. Your profile and CV are never sent to Google or any advertiser.",
        ],
      },
      {
        titre: "Who can access it",
        texte: [
          "Your CV and photo are private: only you and Label Technology administrators can open them.",
          "Providers: Contabo (server hosting, in Germany), Papi.mg (online payment), our email delivery provider, Google if you sign in with Google, and Google Ads and AdSense if you accept advertising cookies. Each receives only what it needs.",
          "AI summaries of offers are produced on our own server from the offers' text: your profile is not sent to any external AI service.",
        ],
      },
      {
        titre: "Cookies",
        texte: [
          "Necessary cookies, always on: sign-in session, chosen language, and a device identifier (2 years) for the trial email limit. The light or dark theme, your cookie choice and the closing of the announcement banner are remembered in your browser.",
          "Google advertising cookies, only with your consent: Google Ads measures whether our ads lead to a sign-up or a payment (plan amount, without your contact details), and AdSense may show ads on public pages. Until you accept in the cookie banner, no Google script is loaded.",
          "You can change your mind at any time with the “Cookies” link at the bottom of the page. Google's rules: policies.google.com/technologies/ads.",
        ],
      },
      {
        titre: "How long we keep it",
        texte: [
          "Account and profile: as long as the account exists. You can delete your CV and photo at any time from your profile.",
          "Payments: as long as accounting and tax rules require.",
          "Server backups: 30 days at most, encrypted.",
        ],
      },
      {
        titre: "Your rights",
        texte: [
          `Under Malagasy law no. 2014-038 on personal data protection, you can access, correct or delete your data, or object to its processing. Write to ${E}: we answer within 30 days.`,
          "You can edit your profile, stop alert emails and delete your CV yourself. Full account deletion is requested by email.",
          "You can also contact the Commission Malagasy de l'Informatique et des Libertés (CMIL).",
        ],
      },
    ],
  },
  conditions: {
    titre: "Terms of use and sale",
    intro: `These terms apply to any use of Label Collectes and any plan purchase. Creating an account or paying for a plan means you accept them. Contact: ${E}. The French version prevails.`,
    sections: [
      {
        titre: "The service",
        texte: [
          "Label Collectes gathers tenders and job offers published by donors, United Nations agencies, NGOs and public procurement portals, sorted by sector, country and deadline.",
          "Searching, filtering, reading offer pages and opening official notices is free. Paid plans are for alert emails.",
        ],
      },
      {
        titre: "Your account",
        texte: [
          "One account per person. Information you give must be accurate and your email verified. You are responsible for keeping your password secret.",
          "A few trial alert emails are free at sign-up (number shown on the home page), once per person and device.",
        ],
      },
      {
        titre: "Plans, prices and payment",
        texte: [
          "Plans and prices are shown on the Subscription page. Prices are in US dollars and paid in ariary: the exact ariary amount is shown on the payment button before you pay.",
          "Payment is made online through Papi.mg (MVola, Orange Money, Airtel Money or bank card). The plan is activated automatically as soon as Papi confirms the payment.",
          "Email pack: a number of emails, with no end date. Monthly plan: one alert email per day for a calendar month. Annual plan: one alert email per day for a year.",
          "There is never more than one email a day. A day without an email (no new offer for you, or a day not chosen in your preferences) is not carried over.",
          "No automatic renewal: nothing is charged at the end of the period; you choose whether to take a plan again.",
        ],
      },
      {
        titre: "Refunds",
        texte: [
          "The service is digital and starts on activation: an activated plan is not refundable.",
          `For a double payment, a payment charged without activation, or an error on our side, write to ${E} within 14 days with the payment reference: the amount is refunded or the plan activated.`,
        ],
      },
      {
        titre: "Published offers",
        texte: [
          "Offers come from third-party sources. Despite our checks, an offer may be changed, cancelled or copied incorrectly: only the official notice is authoritative, check it before applying.",
          "Label Technology is not a party to the contracts or recruitments shown and guarantees no outcome.",
        ],
      },
      {
        titre: "Acceptable use",
        texte: [
          "Automated scraping, bulk resale or republication of the data, getting around the trial email limit or disrupting the service are forbidden.",
          "In case of abuse or fraud, an account may be suspended or deleted.",
        ],
      },
      {
        titre: "Liability",
        texte: [
          "We do our best to keep the service available and emails sent, without guaranteeing uninterrupted availability. Our liability is limited to the amount paid for the current plan.",
        ],
      },
      {
        titre: "Changes and governing law",
        texte: [
          "These terms may change; the update date is shown at the top of the page. A plan already paid keeps the terms in force at the time of payment.",
          "These terms are governed by Malagasy law. Failing an amicable agreement, the courts of Antananarivo have jurisdiction.",
        ],
      },
    ],
  },
  mentions: {
    titre: "Legal notice",
    intro: "Information about the publisher and host of this site.",
    sections: [
      { titre: "Publisher", texte: [] },
      { titre: "Hosting", texte: [HEBERGEUR] },
      {
        titre: "Intellectual property",
        texte: [
          "The Label Collectes brand, the site and its texts belong to Label Technology. Notices remain the property of their authors; links lead to the official publications.",
          "Photos: Unsplash (Unsplash license).",
        ],
      },
    ],
  },
}

const LIBELLES = {
  fr: { formeJuridique: "Forme", adresse: "Siège", nif: "NIF", stat: "STAT", rcs: "RCS", directeurPublication: "Directeur de la publication", email: "Contact", site: "Site" },
  en: { formeJuridique: "Legal form", adresse: "Registered office", nif: "NIF", stat: "STAT", rcs: "RCS", directeurPublication: "Publication director", email: "Contact", site: "Website" },
}

/** Le document dans la langue demandee (francais, sinon anglais), editeur complete. */
export function docLegal(doc: DocLegal, langue: string) {
  const l = langue === "fr" ? "fr" : "en"
  const c = (l === "fr" ? FR : EN)[doc]
  const editeur = [
    EDITEUR.nom,
    ...(Object.keys(LIBELLES[l]) as (keyof (typeof LIBELLES)["fr"])[])
      .filter((k) => EDITEUR[k])
      .map((k) => `${LIBELLES[l][k]}${l === "fr" ? " : " : ": "}${EDITEUR[k]}`),
  ]
  return {
    ...c,
    miseAJour: MISE_A_JOUR[l],
    sections: c.sections.map((s, i) => (doc === "mentions" && i === 0 ? { ...s, texte: editeur } : s)),
  }
}
