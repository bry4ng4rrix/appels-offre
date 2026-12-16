"""Email du jour des utilisateurs : offres pour vous, echeances proches, fin d'abonnement.

1. A chaque traitement complet (`tout`, toutes les 6 h), `preparer` compare les offres
   ajoutees depuis le dernier passage aux criteres de chaque utilisateur qui veut les
   « offres pour vous ». Chaque correspondance au-dessus de son seuil devient une
   Notification « en attente » ; l'unicite (user, offre) interdit les doublons.
2. Une fois par jour, a l'heure reglee par l'admin (Parametres.heure_alertes), le
   planificateur lance `envoyer_alertes` : `envoyer_du_jour` ecrit a chaque utilisateur
   dont c'est un jour d'envoi un seul email avec ce qu'il a choisi de recevoir.
3. Jours d'envoi : choisis par l'utilisateur. Chaque email est paye, dans cet ordre, par
   un abonnement au jour (un email par jour), un lot (Abonnement.emails_restants) ou les
   emails d'essai (Parametres.emails_gratuits) ; admins : sans limite. Plus rien : pas
   d'email, les offres attendent. Echec d'envoi : rien n'est decompte, retente le jour
   d'envoi suivant, jusqu'a TENTATIVES_MAX pour les offres.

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
from apps.offres.models import (Abonnement, Consultation, Inscription, Notification, Parametres,
                                 Preferences)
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


def payeur(user, prefs, gratuits: int, jour=None):
    """Ce qui paie l'email du jour : "illimite", "jour", un Abonnement (lot) ou "gratuit" ; None : plus rien."""
    if est_admin(user):
        return "illimite"
    actifs = Abonnement.actifs(user, jour).select_related("plan")
    if any(a.plan.par_jour for a in actifs):
        return "jour"
    # Le lot qui expire le plus tot d'abord ; les lots sans fin en dernier.
    lot = actifs.filter(emails_restants__gt=0).order_by(F("fin").asc(nulls_last=True), "pk").first()
    if lot:
        return lot
    return "gratuit" if gratuits_restants(user, prefs, gratuits) else None


def gratuits_restants(user, prefs, gratuits: int) -> int:
    """Emails d'essai qui restent ; aucun pour un compte cree depuis une IP deja vue."""
    if prefs.emails_gratuits_envoyes >= gratuits or Inscription.ip_deja_vue(user):
        return 0
    return gratuits - prefs.emails_gratuits_envoyes


def solde(user) -> dict:
    """Emails que le compte peut encore recevoir, pour l'ecran Abonnement et l'admin."""
    if est_admin(user):
        return {"illimites": True, "par_jour_jusqu_au": None, "lots": 0, "gratuits": 0}
    actifs = list(Abonnement.actifs(user).select_related("plan"))
    fins = [a.fin for a in actifs if a.plan.par_jour and a.fin]
    return {"illimites": False, "par_jour_jusqu_au": max(fins, default=None),
            "lots": sum(a.emails_restants for a in actifs),
            "gratuits": gratuits_restants(user, Preferences.de(user), Parametres.charger().emails_gratuits)}


def emails_restants(user, prefs=None, gratuits: int | None = None, jour=None) -> int | None:
    """Emails d'alertes que le compte peut encore recevoir, tous abonnements confondus (None : sans
    limite). Au jour : un par jour jusqu'a la fin la plus lointaine, aujourd'hui compris s'il n'a pas
    encore eu le sien ; plus les lots (gardes pendant un abonnement au jour) et l'essai."""
    if est_admin(user):
        return None
    jour = jour or timezone.localdate()
    prefs = prefs or Preferences.de(user)
    actifs = list(Abonnement.actifs(user, jour).select_related("plan"))
    au_jour = [a for a in actifs if a.plan.par_jour]
    if any(a.fin is None for a in au_jour):
        return None
    debut = jour + timedelta(days=1) if prefs.alertes_envoyees_le == jour else jour
    jours = max((max(a.fin for a in au_jour) - debut).days + 1, 0) if au_jour else 0
    lots = sum(a.emails_restants for a in actifs if not a.plan.par_jour)
    if gratuits is None:
        gratuits = Parametres.charger().emails_gratuits
    return jours + lots + gratuits_restants(user, prefs, gratuits)


def _lien(chemin: str) -> str:
    return f"{settings.FRONTEND_URL}{chemin}"


def _nombre(n: int, singulier: str, pluriel: str) -> str:
    return f"{n} {singulier if n == 1 else pluriel}"


def _offre(o, rang: int, score=None) -> list[str]:
    echeance = o.date_limite.strftime("%d/%m/%Y") if o.date_limite else "non précisée"
    lignes = [f"{rang}. {o.titre}",
              f"   Organisme : {o.organisation or 'non précisé'}",
              f"   Pays : {o.pays or 'non précisé'}",
              f"   Date de clôture : {echeance}"]
    if score is not None:
        lignes.append(f"   Correspondance avec votre profil : {score} %")
    lien = _lien(f"/offres/{quote(o.pk, safe='/')}")
    return lignes + [f"   Consulter l'offre : {lien}", ""]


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
            lignes = ["OFFRES SÉLECTIONNÉES POUR VOUS", "",
                      f"Nous avons trouvé {_nombre(len(notifs), 'nouvelle offre qui correspond', 'nouvelles offres qui correspondent')} "
                      f"à votre profil{', de la plus pertinente à la moins pertinente' if len(notifs) > 1 else ''} :", ""]
            for rang, n in enumerate(notifs, 1):
                lignes += _offre(n.offre, rang, n.score)
            sections.append(lignes)
            marques["notifications"] = [n.pk for n in notifs]
    if "echeances" in prefs.alertes:
        lot = (Consultation.objects.filter(user=user, rappel_le__isnull=True,
                                           offre__date_limite__range=(jour, jour + timedelta(days=RAPPEL_JOURS)))
               .select_related("offre").order_by("offre__date_limite"))
        offres = list({c.offre_id: c.offre for c in lot}.values())
        if offres:
            lignes = ["ANNONCES BIENTÔT CLÔTURÉES", "",
                      f"{_nombre(len(offres), 'annonce que vous avez consultée arrive', 'annonces que vous avez consultées arrivent')} "
                      f"à échéance dans les {RAPPEL_JOURS} prochains jours. Nous vous invitons à finaliser "
                      "votre dossier avant la date de clôture :", ""]
            for rang, o in enumerate(offres, 1):
                lignes += _offre(o, rang)
            sections.append(lignes)
            marques["consultations"] = [o.pk for o in offres]
    if "abonnement" in prefs.alertes:
        actifs = list(Abonnement.actifs(user, jour).select_related("plan"))
        for a in actifs:
            fin_proche = a.fin and a.fin <= jour + timedelta(days=RAPPEL_JOURS) and a.rappel_le is None
            # Deja renouvele : un autre abonnement actif va plus loin.
            relaye = any(b.pk != a.pk and (b.fin is None or b.fin > a.fin) for b in actifs)
            if fin_proche and not relaye:
                sections.append(["VOTRE ABONNEMENT", "",
                                 f"Votre abonnement « {a.plan.nom} » arrive à échéance le {a.fin:%d/%m/%Y}.",
                                 "Pour continuer à recevoir vos alertes sans interruption, "
                                 "nous vous invitons à le renouveler dès maintenant :",
                                 _lien("/abonnement"), ""])
                marques["abonnement"] = a.pk
                break
    return sections, marques


def corps(user, sections, restants: int | None = None) -> str:
    """restants : emails d'alertes qui resteront apres celui-ci (None : sans limite, rien n'est dit)."""
    lignes = [f"Bonjour {user.first_name}," if user.first_name else "Bonjour,", "",
              "Voici votre récapitulatif Label Collectes du jour.", ""]
    for s in sections:
        lignes += s
    if restants == 0:
        lignes += ["C'était votre dernier email d'alertes. Pour continuer à recevoir les offres qui vous "
                   f"correspondent, choisissez une formule : {_lien('/abonnement')}", ""]
    elif restants is not None:
        lignes += [f"Il vous reste {_nombre(restants, 'email', 'emails')} d'alertes. "
                   f"Détail de vos formules : {_lien('/abonnement')}", ""]
    lignes += ["Nous vous souhaitons pleine réussite dans vos démarches.", "",
               "Bien cordialement,", "L'équipe Label Collectes", "", "",
               "Vous recevez cet email car vous avez activé les alertes par email sur Label Collectes.",
               "Vous pouvez à tout moment choisir les jours d'envoi, le contenu de ces emails "
               f"ou vous désinscrire depuis votre profil : {_lien('/profil')}"]
    return "\n".join(lignes)


def sujet(marques) -> str:
    n = len(marques.get("notifications", []))
    if n:
        texte = _nombre(n, "nouvelle offre correspond", "nouvelles offres correspondent") + " à votre profil"
    elif len(marques.get("consultations", [])) == 1:
        texte = "Une annonce que vous avez consultée sera bientôt clôturée"
    elif marques.get("consultations"):
        texte = "Des annonces que vous avez consultées seront bientôt clôturées"
    else:
        texte = "Votre abonnement arrive bientôt à échéance"
    return settings.ACCOUNT_EMAIL_SUBJECT_PREFIX + texte


def envoyer_du_jour(maintenant=None) -> dict:
    """Un email par utilisateur dont c'est un jour d'envoi, s'il a quelque chose a recevoir."""
    maintenant = maintenant or timezone.now()
    jour = timezone.localdate(maintenant)
    bilan = {"emails": 0, "offres": 0, "echecs": 0}
    gratuits = Parametres.charger().emails_gratuits
    for user in destinataires().select_related("preferences"):
        prefs = user.preferences
        if prefs.alertes_envoyees_le == jour:
            continue
        if jour.weekday() not in {int(j) for j in prefs.jours_alertes}:
            continue
        paye_par = payeur(user, prefs, gratuits, jour)
        if paye_par is None:
            continue
        sections, marques = contenu(user, prefs, jour)
        if not sections:
            continue
        ids = marques.get("notifications", [])
        restants = emails_restants(user, prefs, gratuits, jour)
        try:
            NotificationService.envoyer_a([user.email], sujet(marques),
                                          corps(user, sections, None if restants is None else restants - 1))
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
        if isinstance(paye_par, Abonnement):
            Abonnement.objects.filter(pk=paye_par.pk).update(emails_restants=F("emails_restants") - 1)
        elif paye_par == "gratuit":
            type(prefs).objects.filter(pk=prefs.pk).update(emails_gratuits_envoyes=F("emails_gratuits_envoyes") + 1)
        bilan["emails"] += 1
        bilan["offres"] += len(ids)
    return bilan


def traiter() -> dict:
    """A la main (`envoyer_alertes`) et chaque jour par le planificateur."""
    return {"creees": preparer(), **envoyer_du_jour()}
