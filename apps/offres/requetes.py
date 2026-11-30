"""Selection des offres, partagee par les API (views_app, views_api, views_public) :
filtres de la liste, annotations (urgence, titre lisible), points de la carte,
contextes de l'administration, export CSV/JSON.

C'etait le module de l'ancienne interface web Django, retiree : le site est le
frontend Next.js. Il ne reste ici aucune page, seulement ces fonctions.
"""

import csv
from datetime import date, timedelta

from django.db.models import Count, Max, Q
from django.http import HttpResponse, JsonResponse
from django.utils import timezone

from .comptes import admin_requis
from .models import (PRESUMEE_CLOSE_JOURS, Offre, Pays, Secteur,
                     Tache)
from .scrapers import REGISTRE_SCRAPERS
from .services import geo
from .operations import CRITERES_SCORE
from .services.taches import prochaine_execution

from .services.classifier import RuleBasedClassifier
from .services.taxonomie import code_pays

# Secteurs connus pour guider le tri ; le catalogue et les valeurs déjà
# présentes en base restent disponibles sans modifier le code.
SECTEURS = {code: code.replace("_", " ").capitalize()
            for code in RuleBasedClassifier.SECTEURS}
SECTEURS_SUIVIS = list(SECTEURS)


def secteurs_disponibles():
    libelles = dict(SECTEURS)
    libelles.update(Secteur.objects.filter(actif=True).values_list("code", "nom"))
    inactifs = set(Secteur.objects.filter(actif=False).values_list("code", flat=True))
    codes = set(Offre.objects.exclude(secteur__isnull=True).exclude(secteur="")
                .values_list("secteur", flat=True))
    # Expose aussi les secteurs connus sans attendre leur première offre.
    codes.update(Secteur.objects.filter(actif=True).values_list("code", flat=True))
    codes.update(SECTEURS_SUIVIS)
    return sorted(((code, libelles.get(code, code.replace("_", " ").capitalize()))
                   for code in codes if code != "autre" and code not in inactifs),
                  key=lambda x: (x[1].casefold(), x[0]))


def pays_disponibles():
    """Pays et libellés de lieu actifs dans le catalogue des filtres."""
    return list(Pays.objects.filter(actif=True).values_list("code", "nom"))

#: Offres par page. Au-dela, la page devient longue a parcourir sans gagner
#: en utilite : on vient ici pour reperer, pas pour tout lire.
PAR_PAGE = 27  # multiple de 3 : la grille de cartes tombe juste

CREDITS_EPUISES = ("Plus de crédits aujourd'hui. Revenez demain, "
                   "ou prenez un abonnement depuis le compteur de crédits.")

#: Seuils d'urgence, en jours, pour colorer une echeance.
URGENT = 7
PROCHE = 21


def filtrer(requete):
    """Applique les filtres de l'URL a la liste des offres.

    Renvoie le queryset et un dictionnaire decrivant les filtres actifs, pour
    que le gabarit puisse les reafficher dans le formulaire.
    """
    aujourdhui = timezone.now().date()
    lot = Offre.objects.all()

    etat = requete.GET.get("etat") or "toutes"
    limite_presomption = timezone.now() - timedelta(days=PRESUMEE_CLOSE_JOURS)
    # Une offre que sa source a retiree ou declaree close n'est plus
    # actionnable, quelle que soit son echeance affichee.
    ferme = Q(lien_etat__in=Offre.LIEN_FERME)

    if etat == "actionnables":
        # Le cas courant : ce sur quoi on peut encore agir. Une offre sans
        # echeance y figure tant qu'elle est recente ; passe PRESUMEE_CLOSE_JOURS
        # jours, elle en sort -- voir la constante pour le raisonnement.
        lot = lot.filter(pertinent=True).exclude(ferme).filter(
            Q(date_limite__gte=aujourdhui)
            | Q(date_limite__isnull=True,
                date_publication__gte=limite_presomption.date())
            | Q(date_limite__isnull=True, date_publication__isnull=True,
                date_ajout__gte=limite_presomption))
    elif etat == "cloturees":
        # Offres dont l'echeance est passee ou que la source a retirees / closes.
        lot = lot.filter(pertinent=True).filter(
            Q(date_limite__lt=aujourdhui) | ferme)
    elif etat == "toutes":
        # La vue generale garde les offres consultees, sans noyer la liste
        # avec celles deja expirees ou retirees. Le filtre "cloturees" les
        # rend accessibles a la demande.
        lot = lot.exclude(Q(date_limite__lt=aujourdhui) | ferme)
    elif etat == "retirees":
        # Constatees disparues ou closes chez la source.
        lot = lot.filter(pertinent=True).filter(ferme)
    elif etat == "sans-echeance":
        # Celles que la presomption ecarte : consultables a la demande, parce
        # qu'une presomption n'est pas une certitude.
        lot = lot.filter(pertinent=True, date_limite__isnull=True).filter(
            Q(date_publication__lt=limite_presomption.date())
            | Q(date_publication__isnull=True,
                date_ajout__lt=limite_presomption))
    elif etat == "retenues":
        lot = lot.filter(pertinent=True)
    elif etat == "ecartees":
        lot = lot.filter(pertinent=False)

    nature = requete.GET.get("nature") or ""
    if nature in ("marche", "emploi"):
        lot = lot.filter(nature=nature)
    elif nature == "inconnue":
        lot = lot.filter(nature__isnull=True)

    # Filtre sur toute valeur connue en base, y compris les nouveaux secteurs.
    secteur = requete.GET.get("secteur") or ""
    if secteur in {code for code, _ in secteurs_disponibles()}:
        lot = lot.filter(secteur=secteur)

    pays = requete.GET.get("pays") or ""
    pays_actifs = {code for code, _ in pays_disponibles()}
    if pays in pays_actifs:
        valeurs_pays = [valeur for valeur in
                        Offre.objects.exclude(pays__isnull=True).exclude(pays="")
                        .values_list("pays", flat=True).distinct()
                        if code_pays(valeur) == pays]
        lot = lot.filter(pays__in=valeurs_pays) if valeurs_pays else lot.none()
    elif pays and Pays.objects.filter(code=pays).exists():
        # Une URL conservée après désactivation ne doit pas revenir à toute la base.
        lot = lot.none()

    # La region n'existe pas en base : on traduit le filtre en la liste des
    # valeurs de `pays` qui en relevent, et c'est PostgreSQL qui filtre.
    # Classer 2969 lignes en Python couterait une lecture complete a chaque
    # page.
    demandee = requete.GET.get("region") or ""
    if demandee in geo.LIBELLE:
        lieux = geo.repartir(
            Offre.objects.values_list("pays", flat=True).distinct()
        ).get(demandee, [])
        lot = lot.filter(pays__in=lieux)

    # Lieu EXACT, tel qu'il figure en base. C'est ce que la carte passe quand
    # on clique un point : elle designe un lieu precis, pas une region.
    lieu = requete.GET.get("lieu") or ""
    if lieu:
        lot = lot.filter(pays=lieu)

    recherche = (requete.GET.get("q") or "").strip()
    if recherche:
        lot = lot.filter(Q(titre__icontains=recherche)
                         | Q(organisation__icontains=recherche)
                         | Q(categorie__icontains=recherche))

    # La période porte sur la date limite de l'offre. Les bornes sont
    # inclusives ; une saisie invalide reste visible dans le formulaire mais
    # n'est pas envoyée à PostgreSQL.
    date_de = (requete.GET.get("date_de") or "").strip()
    date_a = (requete.GET.get("date_a") or "").strip()
    try:
        date_de_valide = date.fromisoformat(date_de) if date_de else None
    except ValueError:
        date_de_valide = None
    try:
        date_a_valide = date.fromisoformat(date_a) if date_a else None
    except ValueError:
        date_a_valide = None
    if date_de_valide:
        lot = lot.filter(date_limite__gte=date_de_valide)
    if date_a_valide:
        lot = lot.filter(date_limite__lte=date_a_valide)

    filtres = {"etat": etat, "nature": nature, "secteur": secteur, "pays": pays,
               "region": demandee, "lieu": lieu, "q": recherche, "date_de": date_de, "date_a": date_a}
    return lot, filtres


def urgence(offre, aujourdhui):
    """Qualifie l'echeance : sans date, presumee close, passee, urgente...

    Une offre SANS date limite n'est jamais dite close avec certitude : on ne
    peut pas l'affirmer. C'est le cas de toute la source BAD, dont l'echeance
    ne figure que dans le PDF du dossier. Passe PRESUMEE_CLOSE_JOURS jours depuis sa
    collecte, elle bascule en "presumee" -- l'ecran affiche alors son age, de
    sorte que le lecteur juge sur pieces plutot que sur un mot.
    """
    if not offre.date_limite:
        # La date de publication prime : elle dit l'age reel de l'avis, alors
        # que date_ajout ne dit que la date de notre collecte.
        if offre.date_publication:
            age = (aujourdhui - offre.date_publication).days
        else:
            age = (timezone.now() - offre.date_ajout).days
        if age >= PRESUMEE_CLOSE_JOURS:
            return "presumee", age
        return "inconnue", age
    jours = (offre.date_limite - aujourdhui).days
    if jours < 0:
        return "passee", jours
    if jours <= URGENT:
        return "urgente", jours
    if jours <= PROCHE:
        return "proche", jours
    return "lointaine", jours


def libelles_secteurs() -> dict:
    """Code -> nom affiche, secteurs desactives compris (une offre peut encore en porter un)."""
    return {**SECTEURS, **dict(Secteur.objects.values_list("code", "nom"))}


def titre_lisible(titre: str) -> str:
    """Un titre ecrit TOUT EN MAJUSCULES par sa source passe en casse de phrase.

    Les references (mots porteurs d'un chiffre : "RFP-2026/014") restent telles
    quelles. shortcut: les sigles sans chiffre ("UNICEF") passent en minuscules ;
    tenir une liste de sigles si cela gene a l'usage.
    """
    lettres = [c for c in titre or "" if c.isalpha()]
    if len(lettres) < 8 or sum(c.isupper() for c in lettres) < 0.8 * len(lettres):
        return titre
    texte = " ".join(m if any(c.isdigit() for c in m) else m.lower() for m in titre.split(" "))
    return texte[:1].upper() + texte[1:]


#: Nom lisible de chaque source ("Grants.gov (Etats-Unis)" plutot que "grants_gov").
NOMS_SOURCES = {s.source_key: s.nom for s in REGISTRE_SCRAPERS}


def annoter(offre, aujourdhui=None, libelles=None):
    """Attributs d'affichage : etat d'echeance, region, libelle du secteur, source."""
    offre.source_nom = NOMS_SOURCES.get(offre.source) or offre.source
    offre.titre_lisible = titre_lisible(offre.titre)
    offre.etat_echeance, offre.jours = urgence(offre, aujourdhui or timezone.now().date())
    code = offre.secteur or ""
    offre.secteur_libelle = (libelles or libelles_secteurs()).get(
        code, code.replace("_", " ").capitalize())
    offre.region = geo.region(offre.pays)
    offre.region_libelle = geo.LIBELLE[offre.region]
    return offre


def agreger_par_lieu(lot) -> dict:
    """Les offres d'un queryset agregees par lieu, pour la carte.

    Un point par LIEU et non par offre : Madagascar en compte une centaine, et
    autant de marqueurs superposes au meme endroit ne se distingueraient pas.
    Le rayon dit le volume, l'infobulle donne le detail.

    Partagee entre la vue web et l'API : un tableau de bord externe doit voir
    la meme carte que l'ecran.
    """
    aujourdhui = timezone.now().date()
    secteurs = [code for code, _ in secteurs_disponibles()]

    par_lieu = {}
    sans_position = 0
    # Des tuples plutot que des objets Offre : 4x moins cher sur des milliers de lignes.
    for pk, titre, pays, nature, secteur, date_limite in lot.values_list(
            "id", "titre", "pays", "nature", "secteur", "date_limite"):
        position = geo.point(pays)
        if position is None:
            sans_position += 1
            continue
        cle = (pays or "").strip()
        entree = par_lieu.get(cle)
        if entree is None:
            entree = par_lieu[cle] = {
                "lieu": cle,
                "lat": position[0],
                "lon": position[1],
                "region": geo.LIBELLE[geo.region(pays)],
                "total": 0, "marches": 0, "emplois": 0, "urgentes": 0,
                **{code: 0 for code in secteurs},
                "exemples": [],
            }
        entree["total"] += 1
        if nature == "marche":
            entree["marches"] += 1
        elif nature == "emploi":
            entree["emplois"] += 1
        if secteur in secteurs:
            entree[secteur] += 1
        if date_limite and 0 <= (date_limite - aujourdhui).days <= URGENT:
            entree["urgentes"] += 1
        # Trois titres suffisent a se faire une idee ; au-dela l'infobulle
        # deviendrait une page.
        if len(entree["exemples"]) < 3:
            entree["exemples"].append({"id": pk, "titre": titre[:90]})

    points = sorted(par_lieu.values(), key=lambda p: -p["total"])
    return {
        "points": points,
        "total": sum(p["total"] for p in points),
        "sans_position": sans_position,
    }


# ---------------------------------------------------------------- actions


def _contexte_sources():
    """Les sources collectées, dans l'ordre de la collecte, avec ce qu'elles ont rapporté."""
    bilan = {l["source"]: l for l in Offre.objects.values("source")
             .annotate(total=Count("id"), derniere=Max("date_ajout"))}
    return {"lignes_sources": [
        {"scraper": s, "domaine": s.site.split("/")[2] if "//" in s.site else s.site,
         "total": bilan.get(s.source_key, {}).get("total", 0),
         "derniere": bilan.get(s.source_key, {}).get("derniere")}
        for s in REGISTRE_SCRAPERS]}


def _contexte_parametres(reglages):
    return {"reglages": reglages,
            "prochain": prochaine_execution(timezone.localtime(), reglages.intervalle_collecte,
                                            reglages.pause_weekend),
            "dernier_auto": Tache.objects.filter(automatique=True).exclude(nom="nuit").first(),
            "derniere_nuit": Tache.objects.filter(nom="nuit").first()}


def _contexte_pertinence(reglages):
    poids = reglages.ponderation()
    return {"criteres_score": [(code, libelle, poids[code]) for code, libelle in CRITERES_SCORE],
            "total_poids": sum(poids.values())}


def _contexte_secteurs():
    comptes = dict(Offre.objects.exclude(secteur__isnull=True).exclude(secteur="")
                   .values("secteur").annotate(total=Count("id"))
                   .values_list("secteur", "total"))
    lignes = [{"secteur": secteur, "nombre_offres": comptes.get(secteur.code, 0)}
              for secteur in Secteur.objects.all()]
    return {"lignes_secteurs": lignes}


def _contexte_pays():
    comptes = {}
    lieux = (Offre.objects.exclude(pays__isnull=True).exclude(pays="")
             .values("pays").annotate(total=Count("id")))
    for ligne in lieux:
        code = code_pays(ligne["pays"])
        comptes[code] = comptes.get(code, 0) + ligne["total"]
    lignes = [{"pays": pays, "nombre_offres": comptes.get(pays.code, 0)}
              for pays in Pays.objects.all()]
    return {"lignes_pays": lignes}


CHAMPS_EXPORT = ["id", "source", "titre", "organisation", "pays", "date_publication",
                 "date_limite", "nature", "secteur", "categorie", "raison", "lien",
                 "lien_etat", "suivi__statut"]


@admin_requis  # l'export contient les liens officiels : hors du regime des credits
def exporter(requete):
    """La selection courante (memes filtres que la liste) en CSV ou JSON."""
    lot, _ = filtrer(requete)
    lignes = lot.order_by("date_limite", "-date_ajout").values(*CHAMPS_EXPORT)
    nom = f"offres-{timezone.now():%Y%m%d}"
    if requete.GET.get("format") == "json":
        reponse = JsonResponse(list(lignes), safe=False, json_dumps_params={"ensure_ascii": False})
        reponse["Content-Disposition"] = f'attachment; filename="{nom}.json"'
        return reponse
    reponse = HttpResponse(content_type="text/csv; charset=utf-8")
    reponse["Content-Disposition"] = f'attachment; filename="{nom}.csv"'
    reponse.write("\ufeff")  # BOM : Excel lit alors l'UTF-8 correctement
    ecrivain = csv.DictWriter(reponse, fieldnames=CHAMPS_EXPORT)
    ecrivain.writeheader()
    ecrivain.writerows(lignes)
    return reponse


