"""Constantes des sources de collecte, reprises de l'ancien config.py.

Importees dans Offre/settings.py : elles sont donc lisibles via
django.conf.settings comme tout autre reglage.
"""

# --- Source : UNjobnet (scraping HTML) ---
UNJOBNET_BASE_URL = "https://www.unjobnet.org/jobs"
UNJOBNET_MAX_PAGES = 300  # garde-fou, la boucle s'arrete normalement bien avant
# Au tout premier lancement, aucun ID n'est connu : sans plafond on
# remonterait tout l'historique des deux sites et on enverrait des milliers
# d'items au LLM d'un seul coup. On se limite aux plus recents.
# Mettre None pour ne pas plafonner (equivaut a "manage.py veille --complet").
FIRST_RUN_MAX_ITEMS = 100

# Politesse envers unjobnet : pause entre deux pages. Sur un rattrapage
# complet (~273 pages) cela evite de marteler le site.
UNJOBNET_PAGE_DELAY = 0.4

# --- Source : Banque mondiale (API de recherche publique, sans cle) ---
BM_BASE_URL = "https://search.worldbank.org/api/v3/projects"
BM_DETAIL_URL = "https://projects.banquemondiale.org/fr/projects-operations/project-detail/{id}"
# Codes pays ISO-2. L'API ne gere PAS plusieurs codes dans une meme requete
# ("MG,MZ" renvoie 0 resultat) : le scraper interroge un pays a la fois.
# Liste vide = tous les pays (28 000 projets, a reserver a un usage cible).
BM_PAYS = ["MG"]
BM_PAGE_SIZE = 50
BM_MAX_PAGES = 100  # garde-fou, comme pour les autres sources

# --- Source : avis de passation de marches Banque mondiale ---
# C'est l'API derriere projects.banquemondiale.org/fr/projects-operations/opportunities
BM_AVIS_URL = "https://search.worldbank.org/api/v2/procnotices"
BM_AVIS_DETAIL_URL = (
    "https://projects.banquemondiale.org/fr/projects-operations/procurement-detail/{id}"
)
# Noms de pays EXACTS (champ project_ctry_name), pas des codes ISO. Le filtre
# countryname_exact/countrycode est ignore par l'API et renvoie tout.
# Elargi au monde entier le 19/11/2026 (502 avis ouverts sur les 3 000 plus
# recents, dans plus de 90 pays, contre 12 pour Madagascar seul). Le tri par
# profil et par pays fait ensuite le filtre. Pour revenir en arriere :
# ["Madagascar"].
BM_AVIS_PAYS = []
# On interroge type par type : "Contract Award" (8174 avis sur 11277 pour
# Madagascar) recense des marches deja attribues, sans interet pour une veille.
BM_AVIS_TYPES = [
    "Request for Expression of Interest",
    "Invitation for Bids",
    "General Procurement Notice",
    "Invitation for Prequalification",
]
# Ne garder que les avis dont la date limite de depot n'est pas passee.
BM_AVIS_OUVERTS_SEULEMENT = True
# Certains avis n'ont pas de date limite (les "General Procurement Notice" n'en
# ont jamais). Les garder tous ferait remonter des avis de 2011 ; les jeter tous
# ferait perdre un avis recent dont le champ manque. On se fie donc a la date de
# publication au-dela de ce delai.
BM_AVIS_SANS_DATE_MAX_JOURS = 90
BM_AVIS_PAGE_SIZE = 50
BM_AVIS_MAX_PAGES = 100

# --- Source : Banque africaine de developpement (BAD / AfDB) ---
# Page publique rendue cote serveur : https://www.afdb.org/fr/documents/project-related-procurement
# Verifie le 20/08/2026 : robots.txt autorise ce chemin. Les conditions
# n'interdisent pas la collecte, seulement "resell, redistribute or create
# derivative works for commercial purposes" sans accord ecrit -- collecte
# interne uniquement, pas de rediffusion.
BAD_BASE_URL = "https://www.afdb.org/fr/documents/project-related-procurement"
BAD_DETAIL_BASE = "https://www.afdb.org"
# robots.txt impose "Crawl-delay: 10". Ce n'est pas un reglage de confort :
# c'est une consigne du site, a respecter.
BAD_PAGE_DELAY = 10
BAD_MAX_PAGES = 50  # 20 avis par page ; garde-fou comme les autres sources
# Marches deja attribues : sans interet pour une veille d'opportunites.
# On cible le radical "bution de ..." et non l'orthographe complete : le site
# publie "Attribution", mais aussi "Attruibution" et "Atribution" -- des fautes
# de frappe reelles, relevees sur 802 avis. Une liste d'orthographes exactes
# laisserait passer ces avis.
BAD_TYPES_EXCLUS = ["contract award", "bution de marche", "bution de contrat"]

# --- Source : ARMP Madagascar (marches publics nationaux) ---
# Autorite de Regulation des Marches Publics. Verifie le 21/08/2026 : aucun
# robots.txt, aucune mention legale, aucun copyright -- les avis sont publies
# pour etre lus par les candidats.
# Le site ne repond qu'en HTTP : pas de HTTPS disponible.
ARMP_BASE_URL = "http://www.armp.mg/marches_publics/"
# Toute la page tient en une requete (~800 Ko, 424 avis) : ni pagination ni
# delai de politesse a prevoir.
ARMP_OUVERTS_SEULEMENT = True

# --- Source : FID Madagascar (Fonds d'Intervention pour le Developpement) ---
# Le site est sous WordPress et expose son API REST publiquement : on
# l'interroge plutot que de scraper /appels-doffres/. La page HTML n'affiche
# une date de cloture que pour 8 avis sur 100 et melange appels d'offres,
# resultats et attributions -- l'API donne une date fiable et des categories.
# Verifie le 21/08/2026 : robots.txt autorise tout ("Disallow:" vide).
FID_API_URL = "https://www.fid.mg/wp-json/wp/v2/posts"
# Categories pertinentes. Volontairement exclues : 15 "Resultats des appels
# d'offre" et 80 "Avis d'attribution des marches" (marches deja attribues),
# ainsi que 17 "Emplois" (postes salaries, pas des prestations).
FID_CATEGORIES = [
    14,   # Appel d'offre                     (740 articles)
    16,   # Appel a manifestation d'interet   (207)
    49,   # Avis de consultation              (385)
    50,   # Demande de cotations              (2)
]
FID_PAGE_SIZE = 100      # maximum autorise par l'API WordPress
FID_PAGE_DELAY = 0.5     # aucune consigne dans robots.txt, simple politesse
FID_MAX_PAGES = 20       # garde-fou : 20 x 100 couvre largement chaque categorie
# Un avis sans date de cloture lisible est retenu s'il a ete publie recemment.
# Sans ce plafond, les 740 appels d'offres archives depuis 2018 remonteraient.
FID_MAX_JOURS = 45

# --- Source : WWF Madagascar ---
# Page unique melangeant appels d'offres et postes salaries : le tri par le
# LLM fait le depart, son prompt ecartant deja les postes sans prestation.
# Verifie le 21/08/2026 : robots.txt autorise ce chemin et impose
# "Crawl-delay: 10" -- sans effet ici, la source ne fait qu'une requete.
WWF_BASE_URL = "https://www.wwf.mg/rejoignez_nous3/emploi/"
# La liste ne porte pas de date limite, seulement une date de publication.
# Au-dela de ce delai, une annonce est consideree close.
WWF_MAX_JOURS = 60
# Delai entre deux requetes, impose par le robots.txt du site
# ("Crawl-delay: 10"). Il ne jouait pas tant qu'on ne lisait que la page de
# liste ; il joue desormais, l'echeance de depot n'etant lisible que sur la
# fiche de chaque annonce. Compter ~10 s par annonce nouvelle.
WWF_PAGE_DELAY = 10

# --- Source : Madagascar National Parks ---
# Gestionnaire des aires protegees malgaches. WordPress, type de contenu dedie
# `appel_offre`. Verifie le 21/08/2026 : robots.txt n'interdit rien et impose
# "Crawl-delay: 10". L'API REST N'EXPOSE PAS ce type (le plugin Advanced
# Access Manager la restreint) : on passe par le HTML, contrairement au FID.
MNP_BASE_URL = "https://parcs-madagascar.com/appel-doffre/"
MNP_PAGE_DELAY = 10   # consigne du site, pas un reglage de confort
MNP_MAX_PAGES = 10    # garde-fou ; le site en compte 4 au 21/08/2026
MNP_OUVERTS_SEULEMENT = True

# --- Source : TED (Journal officiel des marches europeens) ---
# API publique, sans authentification, en POST (un GET repond 405).
# Cadre le plus favorable du pipeline : la notice legale de TED autorise
# explicitement la reutilisation "for commercial or non-commercial purposes".
TED_API_URL = "https://api.ted.europa.eu/v3/notices/search"
# Codes pays ISO-3. Volontairement restreint : le filtre CPV 72 (services
# informatiques) donne 2929 avis ouverts a l'echelle de l'UE, majoritairement
# reserves aux entreprises etablies dans l'Union.
# Elargi le 19/11/2026 a toute l'Afrique et Haiti : des marches de l'aide
# exterieure, ouverts aux entreprises hors UE (35 avis ouverts au sondage).
# Une seule requete "(A OR B ...)" : pays par pays, l'API repond 429.
TED_PAYS = ["(" + " OR ".join(
    "DZA AGO BEN BWA BFA BDI CPV CMR CAF TCD COM COG COD CIV DJI EGY GNQ ERI SWZ ETH "
    "GAB GMB GHA GIN GNB KEN LSO LBR LBY MDG MWI MLI MRT MUS MAR MOZ NAM NER NGA RWA "
    "STP SEN SYC SLE SOM ZAF SSD SDN TZA TGO TUN UGA ZMB ZWE HTI".split()) + ")"]
TED_PAGE_SIZE = 100
TED_MAX_PAGES = 10

# --- Source : BOAMP (marches publics francais, ocean Indien) ---
# Bulletin officiel des annonces des marches publics, via l'API Opendatasoft
# ouverte : 1 699 819 avis au total. Filtre sur les departements de l'ocean
# Indien, marche francophone proche d'Antananarivo dont les prestations
# numeriques sont realisables a distance.
# RESERVE : le jeu de donnees n'expose pas de champ `license`. La Licence
# Ouverte s'applique vraisemblablement (open data administratif francais),
# mais cela reste A CONFIRMER avant toute rediffusion.
BOAMP_API_URL = ("https://boamp-datadila.opendatasoft.com"
                 "/api/explore/v2.1/catalog/datasets/boamp")
# 974 = La Reunion (21483 avis, 143 ouverts), 976 = Mayotte (8047 avis).
BOAMP_DEPARTEMENTS = ["974", "976"]
BOAMP_PAGE_SIZE = 100
BOAMP_MAX_PAGES = 20

# --- Source : Commission de l'ocean Indien (COI) ---
# Organisation intergouvernementale : Comores, France (La Reunion), Madagascar,
# Maurice, Seychelles. Ses marches sont ouverts aux prestataires des cinq Etats.
# WordPress avec API REST publique. Verifie le 24/08/2026 : robots.txt
# autorise tout ("Disallow:" vide).
COI_API_URL = "https://www.commissionoceanindien.org/wp-json/wp/v2/posts"
# Categories "Opportunites" par annee. ATTENTION : elles ne cloisonnent pas --
# "Opportunites 2025" renvoie aussi les articles de 2026. Le dedoublonnage par
# ID dans le scraper est donc indispensable.
COI_CATEGORIES = [
    1297,   # Opportunites 2026 (20 articles)
    1242,   # Opportunites 2025 (57)
]
COI_PAGE_SIZE = 100
COI_PAGE_DELAY = 0.5
COI_MAX_PAGES = 5
# La COI ne publie pas de date limite : la fraicheur est le seul critere.
COI_MAX_JOURS = 60

# --- Source : Maurice (Public Procurement Portal) ---
# Portail officiel des marches publics mauriciens. WordPress 6.9.4, sans
# pare-feu. Le site ne sert aucun robots.txt -- la requete redirige vers
# l'accueil -- donc aucune restriction n'est declaree. Verifie le 25/08/2026.
#
# La page n'affiche que les avis en cours, une vingtaine, sans pagination :
# une seule requete suffit, et un avis disparait a sa cloture. Il n'y a donc
# pas d'archive a remonter, et le plafond de premier lancement ne mord jamais.
#
# ELIGIBILITE : le Public Procurement Act mauricien prevoit l'International
# Bidding, une societe malgache peut donc soumissionner. Les fournisseurs
# locaux beneficient d'une marge de preference de 30 a 40 % selon leur statut
# (SME, certification "Made in Moris", part d'intrants locaux) : c'est un
# handicap, pas une barriere.
MAURICE_URL = ("https://publicprocurement.govmu.org"
               "/publicprocurement/?page_id=720")
MAURICE_BASE = "https://publicprocurement.govmu.org"

# --- Source : Africa CDC – African Pooled Procurement Mechanism ---
# Le portail officiel publie les appels d'offres de son mécanisme d'achat
# groupé. Au 15/11/2026, l'avis ouvert sur les produits de santé précise que
# les fabricants et fournisseurs internationaux peuvent répondre. On lit
# uniquement le tableau public (titre, échéance, référence, type) et on
# conserve le lien de la fiche officielle. Les fournisseurs doivent vérifier
# les critères précis dans chaque dossier.
AFRICACDC_APPM_URL = "https://africacdc.org/appm/opportunities/"
AFRICACDC_SUPPLY_URL = "https://africacdc.org/supply-chain-division/opportunities/"

# --- Source : Conservation International ---
# ONG environnementale presente a Madagascar. Publie ses appels d'offres pour
# prestataires et consultants externes. Verifie le 25/08/2026 :
#
#   - robots.txt : "Allow: /", autorisation explicite.
#   - Conditions d'utilisation lues en entier (16 835 caracteres) : aucune
#     interdiction de collecte automatisee, de robot ni d'extraction. Cadre
#     juridique le plus net du pipeline apres TED.
#   - Aucune restriction de nationalite dans les appels d'offres examines :
#     l'avis "Biodiversity Hotspots Global Platform" sollicite un "web
#     development firm or consortium", sans clause d'implantation.
#
# La page ne liste que les avis OUVERTS, sans pagination : une requete suffit.
# Volume constate : 6 avis, parus sur un mois, soit environ 80 par an.
#
# RESERVE : les fiches ne portent aucune description, meme en HTML -- la
# substance est dans un PDF. Le tri juge donc sur le seul titre. Cela passe
# ici, les intitules etant descriptifs, la ou les "Avis d'Appel d'Offres
# (AAO)" generiques des Comores avaient fait ecarter cette source.
CONSERVATION_URL = "https://www.conservation.org/procurement-opportunities"
CONSERVATION_BASE = "https://www.conservation.org"

# --- Source : Cameroun, ARMP (Journal des Marches) ---
# Portail de l'Agence de Regulation des Marches Publics, qui republie le
# Journal des Marches : la publication y est une obligation legale du Code
# des marches publics. Sonde le 14/09/2026 :
#
#   - robots.txt : "Disallow:" vide, tout est autorise.
#   - Aucune page de conditions d'utilisation (mentions-legales, cgu, terms :
#     tous 404). Le site ne pose donc aucune restriction a la lecture.
#   - Le catalogue est classe par TYPE d'avis, et chaque liste est paginee
#     par 10, la plus recente en tete. Il n'existe pas de liste "tous types" :
#     filtres?type=avis&val=0 rend la page sans aucun avis.
#
# ELIGIBILITE : chaque fiche porte une rubrique "Participation et origine"
# qui dit si les entreprises etrangeres sont admises ; elle est reprise dans
# la description pour que le tri en tienne compte.
CM_BASE = "https://www.armp.cm"
CM_LISTE = CM_BASE + "/filtres"
CM_DETAIL = CM_BASE + "/details"
#: Valeur du filtre -> libelle. L'ordre est celui du parcours : les avis
#: ouverts aux etrangers d'abord, puisque le plafond de premier lancement
#: peut mordre avant la fin.
CM_TYPES = [
    (4, "Appel d'offres international"),
    (12, "Manifestation d'interet"),
    (1, "Appel d'offres national"),
    (5, "Demande de cotation"),
    (7, "Demande de proposition"),
    (21, "Appel d'offres restreint"),
]
#: Les communiques et additifs modifient un avis existant ; ils n'ont ni
#: objet propre ni echeance (le portail y met 01-01-1970).
CM_TYPES_EXCLUS = {"COMM", "ADDITIF"}
CM_PAGE_DELAY = 1        # aucune consigne dans robots.txt, simple politesse
CM_MAX_PAGES = 20        # par type ; 10 avis par page

# --- Source : Mali, DGMP (Direction Generale des Marches Publics) ---
# Site Drupal de la direction qui publie les dossiers d'appel d'offres et
# les avis de manifestation d'interet. Sonde le 14/09/2026 :
#
#   - robots.txt : le standard Drupal, qui n'interdit que l'administration
#     et la recherche. Les pages d'avis (?q=node/N) sont autorisees, avec
#     "Crawl-delay: 10" -- respecte entre les deux requetes.
#   - Deux tableaux rendus cote serveur, SANS pagination : 1 837 lignes pour
#     les appels d'offres, 1 082 pour les manifestations d'interet, depuis
#     decembre 2020. Deux requetes suffisent a tout lire.
#   - Aucune date limite : la ligne porte l'autorite contractante, le
#     service, le libelle, la date du dossier et le dossier lui-meme (.docx
#     ou .pdf). L'echeance est dans le dossier, non telecharge.
#
# RYTHME : lent et irregulier. 123 dossiers en 2026 contre 421 en 2024, et
# le plus recent date de sept semaines au moment du sondage. Sans echeance,
# un dossier de plus de 30 jours est presume clos au chargement : on ne
# collecte donc que les dossiers recents, pour ne pas depenser le tri sur
# des avis deja perimes.
ML_BASE = "https://www.dgmp.gouv.ml"
ML_LISTES = [
    (ML_BASE + "/?q=node/71", "Appel d'offres"),
    (ML_BASE + "/?q=node/66", "Manifestation d'interet"),
]
ML_PAGE_DELAY = 10       # consigne du robots.txt
ML_MAX_JOURS = 45

# --- Source : Ghana, GHANEPS (Ghana Electronic Procurement System) ---
# Plateforme e-PPS (European Dynamics) de la Public Procurement Authority.
# Sonde le 14/09/2026 :
#
#   - Pas de robots.txt. La page "About" (361 caracteres) ne pose aucune
#     condition ; termsOfUse.do et disclaimer.do repondent 500 : il n'y a
#     pas de conditions d'utilisation publiees.
#   - La recherche rapide "Current Tenders" (searchSelect=6) liste les avis
#     en phase de depot, 10 par page, avec une pagination DisplayTag dont le
#     parametre porte un identifiant de tableau (d-3680175-p=N) constant
#     d'une requete a l'autre.
#   - Chaque fiche (prepareViewCfTWS.do?resourceId=N) est un formulaire
#     "libelle : valeur" : description, type (Goods/Works/Services), methode,
#     code UNSPSC, echeance. resourceId est l'identifiant technique.
#
# Volume constate : 72 avis en cours, dont 67 en "National Competitive
# Tendering" et 5 selections de consultants sur manifestation d'interet.
# La methode est reprise dans la description : le tri peut ecarter ce qui
# est de toute evidence hors de portee.
GH_BASE = "https://www.ghaneps.gov.gh"
GH_LISTE = GH_BASE + "/epps/quickSearchAction.do"
GH_DETAIL = GH_BASE + "/epps/cft/prepareViewCfTWS.do"
GH_PARAM_PAGE = "d-3680175-p"
GH_PAGE_DELAY = 1
GH_MAX_PAGES = 30        # 10 avis par page

# --- Source : Malawi, PPDA (Public Procurement and Disposal of Assets) ---
# Page "Procurement Notices" de l'autorite de regulation. Sonde le
# 14/09/2026 : robots.txt "Disallow:" vide, aucune page de conditions.
#
# Un seul tableau (id="tenderstable"), sans pagination, qui ne liste que
# les avis en cours : 29 lignes au sondage, toutes a echeance future. Six
# colonnes : titre, institution, reference, publication, cloture (les deux
# en ISO), piece jointe PDF. Le titre est souvent laconique ("MEDICAL
# EQUIPMENT1") la ou le nom du PDF est parlant ("RFQ Health RCDF - Supply
# of CSSD and Emergency Treatment Equipment") : il est repris dans la
# description.
#
# Volume et portee : surtout des demandes de cotation a une semaine pour
# des conseils de district, avec quelques appels d'offres nationaux et
# internationaux. Peu de marches par mois, mais la source ne coute qu'une
# requete.
MW_URL = "https://www.ppda.mw/tenders"

# --- Source : Namibie, CPBN (Central Procurement Board of Namibia) ---
# L'office central passe les marches au-dessus des seuils des entites
# publiques : peu d'avis, mais des marches importants (gardiennage d'une
# capitale sur deux ans, fourniture de carburant...). Sonde le 14/09/2026 :
# pas de robots.txt (le chemin rend la page d'accueil), et "Legal Framework"
# est le droit des marches publics, pas des conditions d'utilisation.
#
# La page "Open Bids" (index/external/2) ne liste que les avis ouverts, en
# cartes dans un tableau id="activeBidsTable" : titre suivi de la reference,
# reference, cloture ("14th October, 2026 11:00"), lien vers la fiche
# index/bid/<N>. La fiche ajoute la categorie (Goods, Works, Consultancy,
# Non-Consultancy), l'institution beneficiaire et la date d'emission.
#
# La reference porte la methode : G/ONB = Open National Bidding,
# NCS/OAB = Open Advertised Bidding, OIB = Open International Bidding.
NA_URL = "https://www.cpbn.com.na/index/external/2"
NA_DETAIL_DELAY = 1

# --- Source : Afrique du Sud, eTenders (National Treasury) ---
# Portail national ou TOUTES les entites publiques sud-africaines doivent
# publier leurs avis. Sonde le 14/09/2026 :
#
#   - LICENCE EXPLICITE, la plus nette du pipeline. "Learn More", section 8,
#     data.etenders.gov.za/Home/LearnMore : "National Treasury has licensed
#     the data which allows a user of the data to: Use this data for any
#     purpose including commercial and non-commercial use ; Publish content
#     based on the use of this data ; Re-publish this data providing a link
#     to the original source remains intact." Le lien vers la source est
#     conserve dans chaque offre.
#   - Pas de robots.txt.
#   - Le tableau des opportunites est un DataTables "serverSide" : la page
#     HTML est vide, les donnees viennent de
#     GET /Home/PaginatedTenderOpportunities?status=1&start=N&length=M, qui
#     repond en JSON avec recordsTotal (2 247 avis actifs au sondage) et une
#     ligne complete par avis : numero, description, categorie, type de
#     procedure, entite, province, dates de publication et de cloture, et les
#     documents joints. Il n'y a pas de page de fiche : le detail se deplie
#     dans le tableau. Le lien conserve est celui du document d'avis.
#   - L'API OCDS notee en aout (ocds-api.etenders.gov.za) repond 404.
ZA_LISTE = "https://www.etenders.gov.za/Home/PaginatedTenderOpportunities"
ZA_PAGE = "https://www.etenders.gov.za/Home/opportunities?id=1"
ZA_DOCUMENT = "https://www.etenders.gov.za/home/Download/"
ZA_PAGE_SIZE = 100
ZA_PAGE_DELAY = 1
ZA_MAX_PAGES = 30        # 30 x 100 couvre les 2 247 avis actifs

# --- Source : Maroc, PMMP (Portail Marocain des Marches Publics) ---
# Le portail unique ou la publication est obligatoire (decret 2-12-349). Le
# plus gros gisement francophone du continent : 323 consultations publiees
# en trois jours au sondage du 14/09/2026, une centaine par jour.
#
#   - Conditions d'utilisation lues (10 036 caracteres) : ce sont des
#     prerequis techniques (navigateur, signature electronique), sans aucune
#     clause sur la lecture ou la collecte. robots.txt repond 403.
#   - Application PRADO (PHP) : toute action est un POST qui renvoie l'etat
#     de la page (PRADO_PAGESTATE) et nomme la commande (PRADO_POSTBACK_
#     TARGET). Le scraper enchaine trois postbacks : la recherche avancee
#     bornee sur la date de mise en ligne, le passage a 100 resultats par
#     page, puis la page suivante.
#   - 500 par page fait couper la connexion par le serveur (la page
#     depasserait 15 Mo) ; 100 par page pese 1,9 Mo et met 30 s.
#   - Les champs du formulaire portent des noms trompeurs : c'est
#     "dateMiseEnLigneCalculeStart/End" qui borne la date de mise en ligne,
#     "dateMiseEnLigneStart/End" bornant la date limite de remise des plis.
#
# La fenetre de trois jours couvre largement un passage quotidien, meme
# apres un week-end.
MA_BASE = "https://www.marchespublics.gov.ma"
MA_FORMULAIRE = (MA_BASE + "/index.php?page=entreprise.EntrepriseAdvancedSearch"
                 "&AllCons&EnCours&searchAnnCons")
MA_FENETRE_JOURS = 3
MA_PAGE_SIZE = 100
MA_MAX_PAGES = 10
MA_PAGE_DELAY = 2

# --- Source : Benin, SIGMAP (Portail des Marches Publics) ---
# Application Angular dont la page rend "0 avis" sans JavaScript. L'API
# qu'elle appelle a ete lue dans son code : GET api.marches-publics.bj
# /v2/api/portail/appelsoffres?status=1&page=0&size=100, qui repond en JSON
# (format Spring "content / totalElements"). Sonde le 14/09/2026 : 52 avis
# ouverts, tous avec leur dossier ; ni robots.txt (le chemin rend
# l'application) ni page de conditions dans les menus du portail.
#
# Chaque entree porte l'objet, la reference, le type de marche (Travaux,
# Fournitures, Services, Prestations intellectuelles), l'autorite
# contractante, la date de publication, la date limite de depot, le PDF de
# l'avis et un drapeau "expired". La fiche du portail est
# marches-publics.bj/appels-doffres/<dosID>.
BJ_API = "https://api.marches-publics.bj/v2/api/portail/appelsoffres"
BJ_FICHE = "https://marches-publics.bj/appels-doffres/"
BJ_PAGE_SIZE = 100
BJ_MAX_PAGES = 5

# --- Source : Kenya, PPIP (Public Procurement Information Portal) ---
# Portail de la Public Procurement Regulatory Authority, ou les entites
# publiques kenyanes publient leurs avis. Application Vue dont l'API a ete
# lue dans le code : GET tenders.go.ke/api/active-tenders?page=N (10 par
# page, format Laravel "data / last_page / total"). Sonde le 14/09/2026 :
# 289 avis actifs sur 29 pages.
#
#   - robots.txt : "Disallow:" vide. Pas de conditions d'utilisation : le
#     lien "Disclaimer" du pied de page ne mene nulle part. Les donnees sont
#     celles que le portail expose en OCDS (chaque avis porte un ocid), que
#     le registre d'aout notait sous licence CC BY 4.0.
#   - LIMITE DE DEBIT : 60 requetes par minute (X-RateLimit-Limit), au-dela
#     l'API repond 429 "Too Many Attempts". Le delai entre pages tient le
#     parcours complet sous cette limite.
#   - Trie par echeance CROISSANTE : les nouveautes sont n'importe ou, il
#     faut lire toutes les pages a chaque passage. 29 requetes.
#   - Un parametre per_page provoque une erreur 500 : on se contente de 10.
#
# ELIGIBILITE : les avis "is_reservation" sont reserves aux entreprises
# kenyanes de jeunes, de femmes ou de personnes handicapees (AGPO) ; les
# procedures restreintes et directes ne sont pas ouvertes. Ces trois cas
# sont ecartes a la collecte.
KE_API = "https://tenders.go.ke/api/active-tenders"
KE_FICHE = "https://tenders.go.ke/tenders/"
KE_PAGE_DELAY = 1.5
KE_MAX_PAGES = 60
KE_METHODES_EXCLUES = ("restricted", "direct")
KE_ATTENTE_429 = 65     # la limite est par minute ; on laisse la minute passer


# --- Sources ajoutees le 17/11/2026 (listes Gemini / Perplexity verifiees) ---
# PNUD : toute la liste tient sur une page (523 avis au sondage), Quantum et
# ancien systeme melanges. robots.txt absent (404).
UNDP_URL = "https://procurement-notices.undp.org/"

# JIRAMA : site WordPress, categorie "Appels d'offres" (id 135, 912 articles).
# L'article ne porte que le PDF : pas de date de cloture, on se fie a la
# fraicheur comme pour le FID.
JIRAMA_API_URL = "https://www.jirama.mg/wp-json/wp/v2/posts"
JIRAMA_CATEGORIE = 135
JIRAMA_MAX_JOURS = 45
JIRAMA_MAX_PAGES = 5

# Seychelles, Procurement Oversight Unit : 8 avis par page, trois rubriques.
# La date de cloture n'est que dans le script du compte a rebours.
SC_URL = "https://www.pou.gov.sc/tenders/"
SC_RUBRIQUES = ("civil-works", "goods-and-services", "consultancies")
SC_MAX_PAGES = 5
SC_PAGE_DELAY = 0.5

# Banque islamique de developpement : liste Drupal triee par cloture
# CROISSANTE, actifs en fin de liste (~150 avis sur 3 pages). Le filtre
# ?status=active est ignore par le site : on lit tout et on trie nous-memes.
ISDB_URL = "https://www.isdb.org/project-procurement/tenders"
ISDB_MAX_PAGES = 10
ISDB_PAGE_DELAY = 0.5

# --- Source : UNGM (United Nations Global Marketplace) ---
# Portail commun des achats de l'ONU (ILO, FAO, UNICEF, UNOPS, PNUD...).
# Sonde le 18/11/2026 :
#
#   - API officielle (developer.ungm.org) : acces refuse le 25/08/2026,
#     reserve aux agences onusiennes. On lit donc la page publique.
#   - robots.txt autorise /Public/Notice et ses fiches ; il interdit
#     /Public/Notice/DownloadAllDocuments (protege par reCAPTCHA) et
#     /UNUser/Documents/. Ni l'un ni l'autre n'est appele.
#   - La liste est chargee par POST /Public/Notice/Search (corps JSON), avec
#     l'en-tete RequestVerificationToken lu dans la page et son cookie. Sans
#     jeton : 400. PageSize est fixe a 15 par le serveur (30 ou 50 : 400).
#   - CONDITIONS D'UTILISATION (/Public/Pages/Terms, §5.2, 5.3 et 7.2) :
#     usage personnel uniquement ; aucun contenu ne peut etre "stored in ...
#     or included in any retrieval system or site without the prior written
#     permission of UNGM", ni reproduit sans l'accord ecrit de l'agence. Source
#     activee le 18/11/2026 : l'accord est suivi hors du code. Faute d'accord
#     de rediffusion, la retirer de l'API publique (API_PUBLIQUE_SOURCES_EXCLUES).
UNGM_BASE = "https://www.ungm.org"
UNGM_URL = UNGM_BASE + "/Public/Notice"
UNGM_RECHERCHE = UNGM_BASE + "/Public/Notice/Search"
UNGM_PAGE_SIZE = 15      # impose par le serveur
UNGM_MAX_PAGES = 200     # ~3 000 avis actifs ; garde-fou
# Aucune consigne dans robots.txt, mais le site repond 429 (sans Retry-After)
# apres quelques dizaines de requetes rapprochees : constate le 18/11/2026 a
# 1 s d'intervalle. Un 429 arrete le passage (voir le scraper).
UNGM_PAGE_DELAY = 3
UNGM_TIMEOUT = 60


# --- Sources ajoutees le 19/11/2026 (recherche web) ---
# UE, portail Funding & Tenders : API publique de recherche du portail
# (cle "SEDIA", celle du site lui-meme). La requete doit partir en multipart,
# chaque champ etant un JSON. Types retenus : 0 = marches des institutions et
# des delegations de l'UE, 1 = subventions (Horizon, LIFE...), 2 = appels
# EuropeAid (aide exterieure : Afrique, ocean Indien). Statut 31094502 =
# ouvert. Sonde le 19/11/2026 : 1 352 avis ouverts, 100 par page.
EU_FT_URL = "https://api.tech.ec.europa.eu/search-api/prod/rest/search"
EU_FT_SITE = "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/calls-for-proposals"
EU_FT_TYPES = ["0", "1", "2"]
EU_FT_PAGE_SIZE = 100
EU_FT_MAX_PAGES = 30
EU_FT_PAGE_DELAY = 1
# Sans echeance (deadlineDate ni closingDate) : garde si publie depuis moins de N jours.
EU_FT_SANS_DATE_MAX_JOURS = 90

# Grants.gov (subventions federales americaines) : API publique search2,
# sans cle. Une requete de 1 000 lignes rend tous les avis "posted" (793 au
# sondage du 19/11/2026). Les previsions ("forecasted") ne sont pas encore
# ouvertes : ecartees.
GRANTS_GOV_URL = "https://api.grants.gov/v1/api/search2"
GRANTS_GOV_FICHE = "https://www.grants.gov/search-results-detail/"
GRANTS_GOV_ROWS = 1000

# Ouganda, eGP (Government Procurement Portal) : une page HTML porte tous les
# avis en cours (53 au sondage). robots.txt : "Disallow:" vide. L'objet est
# tronque par le site ("...") : le titre complet est sur la fiche.
UG_URL = "https://egpuganda.go.ug/bid-notices"

# Cote d'Ivoire, DGMP : une page HTML porte tout l'historique (1 456 avis,
# 1,3 Mo), dont 227 encore ouverts au sondage du 19/11/2026. Ni robots.txt
# ni fiche par avis : le lien mene a la liste.
CI_URL = "https://www.marchespublics.ci/appel_offre"

# Ecartees le 19/11/2026 apres sondage :
#   - Find a Tender (Royaume-Uni) : pagination OCDS incoherente (53 avis
#     "tender" sur 10 jours sans lien suivant), fiches en 403.
#   - ReliefWeb : l'API v2 exige un "appname" approuve (403 sinon).
#   - BAsD (ADB), FIDA, OIM, HCR : 403 anti-robot. AFD : 503.
#   - Tanzanie (NeST) : application Angular, API non documentee.
#   - Senegal, Burkina, Togo, Niger, RDC, Guinee, Gabon, Burundi, Djibouti,
#     Comores, Tunisie (TUNEPS) : sites injoignables depuis le serveur.

# --- Sources ajoutees le 19/11/2026, deuxieme vague (recherche mondiale) ---
# Le tri par regles ne lit que le francais et l'anglais : les portails en
# espagnol, portugais ou ukrainien (Espagne PLACSP, Bresil PNCP, Colombie
# SECOP II, Prozorro) repondent tous sans cle mais resteraient "autre".
#
# Enabel (cooperation belge, surtout Afrique francophone) : WordPress, type
# "tenders". L'echeance, le pays et le statut ne sont que sur la fiche.
ENABEL_API = "https://www.enabel.be/fr/wp-json/wp/v2/"
ENABEL_TYPES = ("tenders", "grants")   # marches, appels a propositions
ENABEL_MAX_JOURS = 60
ENABEL_MAX_PAGES = 3
ENABEL_PAGE_DELAY = 1

# LuxDev (cooperation luxembourgeoise) : liste Drupal, 12 avis par page,
# statut "Open" et "Deadline: 16.12.2026" sur chaque carte.
LUXDEV_URL = "https://luxdev.lu/en/tenders/call-tenders"
LUXDEV_BASE = "https://luxdev.lu"
LUXDEV_MAX_PAGES = 15
LUXDEV_PAGE_DELAY = 1

# BERD (EBRD), plateforme ECEPP : une page de 3,9 Mo porte les ~4 100 avis,
# dont 42 a l'etat "Open" au sondage. On s'en tient a cet etat.
EBRD_URL = "https://ecepp.ebrd.com/delta/noticeSearchResults.html"
EBRD_FICHE = "https://ecepp.ebrd.com/delta/viewNotice.html?displayNoticeId="

# Rwanda, Umucyo (e-procurement) : formulaire POST pagine, trie par echeance
# decroissante ; on s'arrete a la premiere page entierement echue.
RW_URL = "https://www.umucyo.gov.rw/eb/bav/selectListAdvertisingListForGU.do"
RW_PAGE_SIZE = 50
RW_MAX_PAGES = 15
RW_PAGE_DELAY = 1

# Canada, CanadaBuys : CSV ouvert (licence du gouvernement ouvert) des avis
# en cours, titres et descriptions en francais et en anglais. 937 avis.
CANADA_CSV = "https://canadabuys.canada.ca/opendata/pub/openTenderNotice-ouvertAvisAppelOffres.csv"

# Nouvelle-Zelande, GETS : flux RSS de tous les avis ouverts (374).
NZ_RSS = "https://www.gets.govt.nz/ExternalRSSFeed.htm"

# Ecartees lors de la deuxieme vague :
#   - Contracts Finder (UK) : 31 avis en deux jours, le volume est parti sur
#     Find a Tender depuis la loi de 2023.
#   - Portails ePPS (Zambie, Chypre, Malte, Irlande) : page vide sans
#     navigateur. simap.ch : 400 sans session navigateur.
#   - Expertise France : 503. SEAO (Quebec) : archives annuelles seulement.
#   - DGMarket : 403. BID, CDB, BEI, KfW : pages introuvables (404).

# --- Troisieme vague (19/11/2026) : sites WordPress, voir scrapers/wordpress.py ---
# L'echeance n'est que dans le PDF joint : on retient les avis recents.
WP_MAX_JOURS = 45
WP_MAX_PAGES = 4
# CEMAC : categorie "Appels d'offres et Recrutements" (36 articles, actifs en 2026).
CEMAC_API = "https://www.cemac.int/wp-json/wp/v2/posts"
CEMAC_CATEGORIE = 71
# Ministere de l'Environnement et du Developpement Durable (Madagascar) : type dedie.
MEDD_API = "https://www.environnement.mg/wp-json/wp/v2/appel_offre"
# GRET (ONG francaise de developpement, presente a Madagascar) : type dedie.
GRET_API = "https://www.gret.org/wp-json/wp/v2/appel_doffres"

# Ecartees lors de la troisieme vague :
#   - Union africaine (au.int/en/bids) : tableau vide. IGAD : rien depuis 2022.
#     BADEA : 3 avis, le dernier en 2024. TDB : categorie vide.
#   - Atexo nouvelle generation (PLACE en France, PMP au Luxembourg) : 10
#     resultats par page, pagination PRADO differente du Maroc ; la France
#     est deja couverte par BOAMP.
#   - PortalJob Madagascar : robots.txt a "content signals", pas d'API.
#   - BOAD, BDEAC, BIDC, UEMOA, CEDEAO, COMESA, SADC, EAC : pages introuvables
#     ou injoignables. ADB (BAsD), Afreximbank : 403.

# --- Quatrieme vague (19/11/2026) : 21 sources, sondees le jour meme ---
# Points d'API WordPress (scrapers/wordpress.py) ; categorie ou type par classe.
WP_SOURCES = {
    "ceeac": "https://ceeac-eccas.org/wp-json/wp/v2/posts",            # 105 + 78 avis
    "agrhymet": "https://www.agrhymet.cilss.int/wp-json/wp/v2/posts",
    "oapi": "https://www.oapi.int/wp-json/wp/v2/posts",
    "amref": "https://www.amref.org/wp-json/wp/v2/posts",              # Tenders + EoI
    "uetcl": "https://www.uetcl.go.ug/wp-json/wp/v2/posts",
    "agetur": "https://www.agetur.bj/wp-json/wp/v2/posts",
    "acbf": "https://www.acbf-pact.org/wp-json/wp/v2/consultancy",
    "sante_sud": "https://www.santesud.org/wp-json/wp/v2/posts",
    "fara": "https://www.faraafrica.org/wp-json/wp/v2/posts",
    "asareca": "https://www.asareca.org/wp-json/wp/v2/posts",
}

# Flux RSS / Atom (scrapers/flux.py). Sans echeance lisible, on garde les
# entrees publiees depuis FLUX_MAX_JOURS.
FLUX_MAX_JOURS = 30
# ReliefWeb (OCHA) : 20 offres d'emploi et de consultance les plus recentes.
# L'API v2 exige un "appname" approuve ; le flux RSS public n'en demande pas.
RELIEFWEB_RSS = "https://reliefweb.int/jobs/rss.xml"
# Uruguay, ARCE : ~900 appels recents, echeance dans la description.
URUGUAY_RSS = "https://www.comprasestatales.gub.uy/consultas/rss/llamados"
# Espagne, PLACSP : flux Atom de 50 entrees chaine par "next" ; un tiers a
# l'etat PUB (publie), le reste en evaluation ou attribue.
PLACSP_ATOM = ("https://contrataciondelestado.es/sindicacion/sindicacion_643/"
               "licitacionesPerfilesContratanteCompleto3.atom")
# La 1re page (50 entrees, 1,3 Mo) met ~12 s ; les suivantes pesent 17 Mo et
# ~3 min chacune (mesure du 19/11/2026). On ne lit que la premiere.
# shortcut: ~17 avis publies par passage ; si la collecte en rate, lire la 2e page de nuit.
PLACSP_MAX_PAGES = 1

# OCDS (scrapers/ocds.py).
OCDS_MAX_PAGES = 20
OCDS_FENETRE_JOURS = 7
CF_URL = "https://www.contractsfinder.service.gov.uk/Published/Notices/OCDS/Search"
PE_URL = "https://contratacionesabiertas.oece.gob.pe/api/v1/releases"
# Paraguay, DNCP : 1 731 processus en "Convocatoria", 10 par page.
PY_URL = "https://www.contrataciones.gov.py/datos/api/v3/doc/search/processes"
PY_FICHE = "https://www.contrataciones.gov.py/licitaciones/convocatoria/{}.html"

# Bresil, PNCP. Modalites : 6 = pregao eletronico, 4 = concorrencia eletronica.
PNCP_URL = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao"
PNCP_FICHE = "https://pncp.gov.br/app/editais/{cnpj}/{ano}/{seq}"
PNCP_MODALITES = (6, 4)
PNCP_FENETRE_JOURS = 2
PNCP_MAX_PAGES = 10
# 1 s entre pages : 429 (Too Many Requests) a la 7e page, constate le 19/11/2026.
PNCP_PAGE_DELAY = 3

# Colombie, SECOP II sur datos.gov.co (Socrata).
SECOP_URL = "https://www.datos.gov.co/resource/p6dx-8zbt.json"
SECOP_FENETRE_JOURS = 7
SECOP_MAX = 1000

# Organisations (scrapers/organisations.py).
UNPD_URL = "https://www.un.org/Depts/ptd/eoi"
UNPD_MAX_PAGES = 5
OSCE_BASE = "https://procurement.osce.org"
OSCE_URL = OSCE_BASE + "/tenders"
OSCE_MAX_PAGES = 5
# Avis sans echeance ("N/A", avis generaux) : gardes s'ils ont moins de N jours.
PAGES_SANS_DATE_MAX_JOURS = 90
OPEC_URL = "https://opecfund.org/work-with-us/project-procurement/current-opportunities"



# Ecartees lors de la quatrieme vague :
#   - AusTender (Australie) : 403 pour un robot qui se declare comme tel.
#   - Chili (Mercado Publico) : jeton personnel requis (inscription gratuite).
#   - Inde (CPPP) : captcha. Bhoutan, Nepal : listes chargees en JavaScript.
#   - Conseil de l'Europe, OCDE, AIEA, ONUDI, ITC, UNRWA, FIDA, OIM : protection anti-robot.
#   - Agregateurs commerciaux (fundsforngos, opportunitydesk...) : republient
#     les appels d'autrui, ecartes.


# --- Cinquieme vague (19/11/2026) ---
# WordPress (scrapers/wordpress.py) : point d'API et filtre de chaque site.
WP_SOURCES.update({
    "miasa": "https://www.miasa.gov.mg/wp-json/wp/v2/posts",          # AO + recrutements
    "education_mg": "https://www.education.gov.mg/wp-json/wp/v2/posts",  # cat. UFP (passation)
    "ader": "https://www.ader.mg/wp-json/wp/v2/posts",
    "csi_mg": "https://www.csi.gov.mg/wp-json/wp/v2/posts",
    "comesa": "https://www.comesa.int/wp-json/wp/v2/posts",
    "cicos": "https://www.cicos.int/wp-json/wp/v2/posts",
    "trademark_africa": "https://trademarkafrica.com/wp-json/wp/v2/posts",
    "solthis": "https://www.solthis.org/wp-json/wp/v2/appel-doffre",
    "action_contre_la_faim": "https://www.actionagainsthunger.org/wp-json/wp/v2/posts",
    # Coordination SUD : les ONG francaises y publient elles-memes leurs appels
    # (une dizaine par jour), avec la date de fin dans acf.date-fin.
    "coordination_sud": "https://www.coordinationsud.org/wp-json/wp/v2/p_appels_offre",
})
# AIIB : achats de la banque (SAP Ariba) et avis des projets qu'elle finance.
AIIB_RSS = "https://www.aiib.org/en/rss/aiib-corporate-procurements-rss.xml"
AIIB_PROJETS_RSS = "https://www.aiib.org/en/rss/aiib-project-procurements-rss.xml"
# Pages HTML (scrapers/organisations.py).
UA_URL = "https://au.int/en/bids"                   # n'affiche que les appels ouverts
RAVINALA_URL = "https://www.ravinala-airports.aero/marches-en-cours/"
UNITAID_URL = "https://unitaid.org/calls-for-proposals/"
# Pakistan, PPRA (EPMS) : ~2 000 appels actifs, 50 par page (1 Mo), les plus recents d'abord.
PAKISTAN_URL = "https://epms.ppra.gov.pk/public/tenders/active-tenders"
PAKISTAN_BASE = "https://epms.ppra.gov.pk"
PAKISTAN_MAX_PAGES = 10
SIERRA_LEONE_URL = "https://nppa.gov.sl/bid/"
# Quebec, SEAO : export hebdomadaire OCDS (~16 Mo, ~300 avis ouverts) sur Donnees Quebec.
SEAO_CKAN = ("https://www.donneesquebec.ca/recherche/api/3/action/package_show"
             "?id=systeme-electronique-dappel-doffres-seao")
# Suisse, simap.ch : API publique ; la liste ne donne pas l'echeance, on garde
# les appels publies depuis SIMAP_FENETRE_JOURS.
SIMAP_URL = "https://www.simap.ch/api/publications/v2/project/project-search"
SIMAP_FICHE = "https://www.simap.ch/fr/project-detail/{}"
SIMAP_FENETRE_JOURS = 20
SIMAP_MAX_PAGES = 30
# New York, City Record (Socrata) : appels ("Solicitation") a echeance future.
NYC_URL = "https://data.cityofnewyork.us/resource/dg92-zbpx.json"
NYC_FICHE = "https://a856-cityrecord.nyc.gov/RequestDetail/{}"

# Ecartees lors de la cinquieme vague :
#   - Pologne (BZP) : 500 avis = 17 Mo (HTML complet inclus), pagination ignoree, textes en polonais.
#   - Ukraine (Prozorro) : titre absent de la liste, une requete par avis ; textes en ukrainien.
#   - Equateur, Rep. dominicaine, Honduras : API OCDS injoignables d'ici.
#   - Guatemala, Kirghizistan, Nigeria, BAD, ADB, ONUDI : Cloudflare.
#   - Fonds vert pour le climat, Fonds mondial : appels dans un portail fournisseur (Oracle, Ariba).
#   - OIF : page lisible mais vide ce jour, structure des lignes inconnue.
#   - IGAD, OMVS, 2iE : plus rien publie depuis 2022-2025.
#   - BEAC : ses "appels d'offres" sont des operations de politique monetaire.
#   - ARE (renewelec.org), GTAI : republient les appels d'autrui.

# --- Sixieme vague (19/11/2026) ---
# Flux RSS.
RBI_RSS = "https://rbi.org.in/tenders_rss.xml"            # Banque centrale indienne, 10 derniers
# Allemagne, service.bund.de : 500 derniers avis federaux, Laender et communes.
BUND_RSS = ("https://www.service.bund.de/Content/Globals/Functions/RSSFeed/"
            "RSSGenerator_Ausschreibungen.xml")
# Royaume-Uni, Find a Tender (au-dessus des seuils) : ~40 avis ouverts par semaine,
# sans curseur de page (verifie le 19/11/2026 ; la pagination posait probleme avant).
FTS_URL = "https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages"
# Pays-Bas, TenderNed : API publique du site ; "AAO" = aankondiging opdracht (avis de marche).
TENDERNED_URL = "https://www.tenderned.nl/papi/tenderned-rs-tns/v2/publicaties"
TENDERNED_FENETRE_JOURS = 14
TENDERNED_MAX_PAGES = 10
# Roumanie, SICAP (e-licitatie.ro) : ~1 100 procedures dont la remise des offres n'est pas passee.
SICAP_URL = "https://www.e-licitatie.ro/api-pub/NoticeCommon/GetCNoticeList/"
SICAP_FICHE = "https://www.e-licitatie.ro/pub/notices/c-notice/v2/view/{}"
SICAP_MAX_PAGES = 10
# Toronto : jeu "Toronto Bids Solicitations" (CKAN, ~850 lignes, ~40 ouvertes).
TORONTO_URL = ("https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/datastore_search"
               "?resource_id=f676f46c-de76-4e94-bba7-0a3951aa0603&limit=5000")
# Socrata (portails de donnees ouvertes americains).
LA_URL = "https://data.lacity.org/resource/hf3r-utnq.json"           # Los Angeles, RAMP
DELAWARE_URL = "https://data.delaware.gov/resource/2hnj-zwix.json"
MONTGOMERY_URL = "https://data.montgomerycountymd.gov/resource/eeq6-nnwe.json"
TXDOT_URL = "https://data.texas.gov/resource/qh8x-rm8r.json"       # lignes de prix, regroupees par projet
# E-Rate (USAC/FCC) : demandes de services telecoms des ecoles et bibliotheques (formulaire 470).
ERATE_URL = "https://datahub.usac.org/resource/jp7a-89nd.json"
# Pages HTML.
SEAE_URL = "https://www.eeas.europa.eu/eeas/tenders_en"   # ~1 400 appels des delegations de l'UE
SEAE_MAX_PAGES = 3          # tri par publication : au-dela, des appels clos
BCE_URL = "https://www.ecb.europa.eu/ecb/jobsproc/tenders/html/index.en.html"
VICTORIA_URL = "https://www.tenders.vic.gov.au/tender/search?preset=open"
ACT_URL = "https://www.tenders.act.gov.au/tender/search?preset=open"
TENDERS_AU_MAX_PAGES = 10
WA_URL = ("https://www.tenders.wa.gov.au/watenders/tender/search/tender-search.do"
          "?action=do-advanced-tender-search")
NRC_URL = "https://www.nrc.no/tenders"
GOAL_URL = "https://www.goalglobal.org/tenders/"
PLAN_URL = "https://plan-international.org/calls-tender/"
ISLAMIC_RELIEF_URL = "https://islamic-relief.org/latest-tenders/"
SFA_URL = "https://scienceforafrica.foundation/tenders"
DRC_URL = "https://drc.ngo/en/tenders/"
WHH_URL = "https://www.welthungerhilfe.org/tenders"
HI_URL = "https://www.hi.org/fr/appels-d-offres"
IRC_URL = "https://www.rescue.org/procurement-policies-and-bid-opportunities"
MEDAIR_URL = "https://www.medair.org/tenders"
ESWATINI_URL = "https://www.esppra.co.sz/tender.php"
CONGO_URL = "https://www.armp.cg/"
HAITI_URL = "https://www.cnmp.gouv.ht/documents/type/appels_offres"
MOZAMBIQUE_URL = "https://www.ufsa.gov.mz/"
# Pages sans echeance lisible (NRC, IRC, HI, Haiti) : appels de quelques semaines.
ONG_SANS_DATE_MAX_JOURS = 30

# Ecartees lors de la sixieme vague :
#   - BCEAO, BOAD : listes chargees en JavaScript. OIF : liste vide ce jour.
#   - AusTender (RSS aussi), NSW, Fonds vert, ADB, IFAD, IFRC, WaterAid, ONUDI : 403 ou Cloudflare.
#   - Inde, impots (RSS) : 403. IITM : titres reduits a un numero d'avis.
#   - Moldavie (MTender), Norvege (Doffin, cle requise), Alberta (cle requise), Kosovo (albanais, pas d'API).
#   - Save the Children, ACTED, JETRO, GeBIZ : listes en JavaScript ou par formulaire POST.
#   - Medecins du Monde, Solidarites, PUI, Concern, Oxfam, CARE : pas de page d'appels trouvee.


# --- Septieme vague (01/12/2026) : 20 sources dans le monde, sondees depuis le VPS ---
# Bonfire (Euna) : portails d'achat de villes, comtes et universites d'Amerique du Nord
# (bonfirehub.com aux Etats-Unis, bonfirehub.ca au Canada). Une liste JSON publique par
# portail, sans compte : numero, titre, date de cloture. Voir scrapers/bonfire.py.
BONFIRE_LISTE = "https://{portail}/PublicPortal/getOpenPublicOpportunitiesSectionData"
BONFIRE_FICHE = "https://{portail}/opportunities/{id}"
BONFIRE_PORTAIL = "https://{portail}/portal/?tab=openOpportunities"
# Communaute du Pacifique (SPC) : un tableau porte tous les avis (~1 200) ; "Advertised" = ouvert.
SPC_URL = "https://spc.int/procurement"
SPC_BASE = "https://spc.int"
# Liban, Autorite des marches publics : les 30 derniers avis, titres en arabe ou en anglais.
LIBAN_URL = "https://ppa.gov.lb/"
# Australie, Territoire du Nord : fragment HTML des appels en cours, 5 par page.
NT_URL = "https://tendersonline.nt.gov.au/Tender/SearchResults/Current"
NT_BASE = "https://tendersonline.nt.gov.au"
NT_MAX_PAGES = 15

# Ecartees lors de la septieme vague :
#   - SPREP, CTBTO, IRENA, NSPA (OTAN), Nouveau-Brunswick : Cloudflare ou 403.
#   - GGGI, OMPI, UPU, BID, ITER, Bahrein, Liberia, Gambie, eTendersNI : listes chargees en JavaScript.
#   - Ecosse (Public Contracts Scotland) : l'API repond sans aucun avis, quel que soit le format de date.
#   - Botswana, Egypte, Somalie, Angola, Algerie, Tchad, Lesotho, Fidji, Vanuatu : injoignables d'ici.
#   - ONG sous WordPress (FAPBM, ALIMA, DanChurchAid, BirdLife, Fauna & Flora, IITA...) : aucune
#     categorie ni type d'appels d'offres dans leur API.
#   - Mesa (Arizona), Illinois : jeux Socrata sans date de cloture.
