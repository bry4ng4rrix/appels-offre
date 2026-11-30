"""Email du jour des utilisateurs : offres pour vous, echeances proches, fin d'abonnement.

1. A chaque traitement complet (`tout`, toutes les 6 h), `preparer` compare les offres
   ajoutees depuis le dernier passage aux criteres de chaque utilisateur qui veut les
   « offres pour vous ». Chaque correspondance au-dessus de son seuil devient une
   Notification « en attente » ; l'unicite (user, offre) interdit les doublons.
2. Une fois par jour, a l'heure reglee par l'admin (Parametres.heure_alertes), le
   planificateur lance `envoyer_alertes` : `envoyer_du_jour` ecrit a chaque utilisateur
   dont c'est un jour d'envoi un seul email avec ce qu'il a choisi de recevoir.
3. Jours d'envoi : choisis par l'utilisateur, plafonnes par son abonnement
   (Plan.alertes_par_semaine ; sans abonnement : Parametres.alertes_sans_abonnement ;
   essai gratuit et admins : 7). Echec d'envoi : retente le jour d'envoi suivant,
   jusqu'a TENTATIVES_MAX pour les offres.

Seules les adresses verifiees recoivent des emails : sinon n'importe qui pourrait
faire envoyer des emails a l'adresse d'un autre.
"""

from datetime import timedelta
from urllib.parse import quote

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import F, Q
from django.utils import timezone

from apps.offres.comptes import est_admin
from apps.offres.models import Abonnement, Consultation, Inscription, Notification, Parametres
from apps.offres.services.correspondance import criteres, ouvertes, score
from apps.offres.services.notification import NotificationService

#: Premier passage : on remonte d'une journée, pas sur toute la base.
PREMIER_PASSAGE = timedelta(hours=24)
#: Rappels « ferme bientot » et « abonnement se termine » : dans les N jours.
RAPPEL_JOURS = 3
#: Au-dela, les offres attendent l'email suivant (un email lisible, pas une liste sans fin).
OFFRES_PAR_EMAIL = 30


def destinataires():
    """Comptes actifs, alertes acceptées, adresse principale vérifiée."""
    return (get_user_model().objects.filter(
        is_active=True, preferences__notifications=True,
        emailaddress__primary=True, emailaddress__verified=True).distinct())


def preparer(maintenant=None) -> int:
    """Crée les notifications en attente. Renvoie le nombre de créations."""
    maintenant = maintenant or timezone.now()
    with transaction.atomic():
        reglages = Parametres.objects.select_for_update().get(pk=Parametres.charger().pk)
        depuis = reglages.alertes_depuis or maintenant - PREMIER_PASSAGE
        nouvelles = ouvertes().filter(date_ajout__gt=depuis, date_ajout__lte=maintenant)
        if settings.API_PUBLIQUE_SOURCES_EXCLUES:
            # Sources qui interdisent la rediffusion : elles ne sortent pas par email.
            nouvelles = nouvelles.exclude(source__in=settings.API_PUBLIQUE_SOURCES_EXCLUES)
        nouvelles = list(nouvelles)
        poids = reglages.ponderation()
        a_creer = []
        for user in destinataires().select_related("preferences") if nouvelles else []:
            if "offres" not in user.preferences.alertes:
                continue
            c = criteres(user)
            for offre in nouvelles:
                if c.types and offre.nature not in c.types:
                    continue
                s = score(offre, c, poids)
                if s >= c.seuil and not c.vide:
                    a_creer.append(Notification(user=user, offre=offre, score=s))
        Notification.objects.bulk_create(a_creer, ignore_conflicts=True)
        reglages.alertes_depuis = maintenant
        reglages.save(update_fields=["alertes_depuis"])
    return len(a_creer)


def jours_autorises(user) -> int:
    """Jours d'email par semaine permis : le meilleur des abonnements actifs."""
    if est_admin(user) or Inscription.essai(user):
        return 7
    plans = [a.plan.alertes_par_semaine for a in Abonnement.actifs(user).select_related("plan")]
    return max(plans) if plans else Parametres.charger().alertes_sans_abonnement


def jours_effectifs(choisis, quota: int) -> list[int]:
    """Les jours choisis, dans l'ordre de la semaine, dans la limite du quota
    (le quota a pu baisser depuis le choix : fin d'essai, d'abonnement)."""
    return sorted({int(j) for j in choisis if 0 <= int(j) <= 6})[:quota]


def _lien(chemin: str) -> str:
    return f"{settings.FRONTEND_URL}{chemin}"


def _offre(o) -> list[str]:
    echeance = o.date_limite.strftime("%d/%m/%Y") if o.date_limite else "non précisée"
    return [o.titre, f"{o.organisation or '-'} — {o.pays or '-'} — clôture : {echeance}",
            _lien(f"/offres/{quote(o.pk, safe='/')}")]


def contenu(user, prefs, jour):
    """Sections de l'email du jour, et ce qu'il faudra marquer comme envoye."""
    sections, marques = [], {}
    if "offres" in prefs.alertes:
        notifs = list(Notification.objects
                      .filter(Q(statut=Notification.EN_ATTENTE)
                              | Q(statut=Notification.ECHEC, tentatives__lt=Notification.TENTATIVES_MAX),
                              user=user)
                      .select_related("offre").order_by("-score")[:OFFRES_PAR_EMAIL])
        if notifs:
            lignes = [f"{len(notifs)} nouvelle(s) offre(s) correspondent à votre profil :", ""]
            for n in notifs:
                titre, detail, lien = _offre(n.offre)
                lignes += [f"[{n.score} %] {titre}", detail, lien, ""]
            sections.append(lignes)
            marques["notifications"] = [n.pk for n in notifs]
    if "echeances" in prefs.alertes:
        lot = (Consultation.objects.filter(user=user, rappel_le__isnull=True,
                                           offre__date_limite__range=(jour, jour + timedelta(days=RAPPEL_JOURS)))
               .select_related("offre").order_by("offre__date_limite"))
        offres = list({c.offre_id: c.offre for c in lot}.values())
        if offres:
            lignes = [f"{len(offres)} annonce(s) que vous avez ouverte(s) ferme(nt) bientôt :", ""]
            for o in offres:
                lignes += [*_offre(o), ""]
            sections.append(lignes)
            marques["consultations"] = [o.pk for o in offres]
    if "abonnement" in prefs.alertes:
        actifs = list(Abonnement.actifs(user, jour).select_related("plan"))
        for a in actifs:
            fin_proche = a.fin and a.fin <= jour + timedelta(days=RAPPEL_JOURS) and a.rappel_le is None
            # Deja renouvele : un autre abonnement actif va plus loin.
            relaye = any(b.pk != a.pk and (b.fin is None or b.fin > a.fin) for b in actifs)
            if fin_proche and not relaye:
                sections.append([f"Votre plan « {a.plan.nom} » se termine le {a.fin:%d/%m/%Y}.",
                                 f"Pour garder vos crédits, renouvelez-le : {_lien('/abonnement')}", ""])
                marques["abonnement"] = a.pk
                break
    return sections, marques


def corps(user, sections) -> str:
    lignes = [f"Bonjour {user.first_name or ''},".replace(" ,", ","), ""]
    for s in sections:
        lignes += s
    lignes.append(f"Jours d'envoi, contenu et désinscription : {_lien('/profil')}")
    return "\n".join(lignes)


def sujet(marques) -> str:
    n = len(marques.get("notifications", []))
    if n:
        return f"{n} nouvelle(s) offre(s) pour vous"
    if marques.get("consultations"):
        return "Des annonces que vous suivez ferment bientôt"
    return "Votre abonnement se termine bientôt"


def envoyer_du_jour(maintenant=None) -> dict:
    """Un email par utilisateur dont c'est un jour d'envoi, s'il a quelque chose a recevoir."""
    maintenant = maintenant or timezone.now()
    jour = timezone.localdate(maintenant)
    bilan = {"emails": 0, "offres": 0, "echecs": 0}
    for user in destinataires().select_related("preferences"):
        prefs = user.preferences
        if prefs.alertes_envoyees_le == jour:
            continue
        if jour.weekday() not in jours_effectifs(prefs.jours_alertes, jours_autorises(user)):
            continue
        sections, marques = contenu(user, prefs, jour)
        if not sections:
            continue
        ids = marques.get("notifications", [])
        try:
            NotificationService.envoyer_a([user.email], sujet(marques), corps(user, sections))
        except Exception as exc:
            Notification.objects.filter(pk__in=ids).update(
                statut=Notification.ECHEC, tentatives=F("tentatives") + 1, erreur=str(exc)[:500])
            bilan["echecs"] += 1
            continue
        Notification.objects.filter(pk__in=ids).update(
            statut=Notification.ENVOYEE, envoye_le=maintenant, tentatives=F("tentatives") + 1, erreur="")
        Consultation.objects.filter(user=user, offre_id__in=marques.get("consultations", [])).update(
            rappel_le=maintenant)
        if "abonnement" in marques:
            Abonnement.objects.filter(pk=marques["abonnement"]).update(rappel_le=maintenant)
        type(prefs).objects.filter(pk=prefs.pk).update(alertes_envoyees_le=jour)
        bilan["emails"] += 1
        bilan["offres"] += len(ids)
    return bilan


def traiter() -> dict:
    """A la main (`envoyer_alertes`) et chaque jour par le planificateur."""
    return {"creees": preparer(), **envoyer_du_jour()}
