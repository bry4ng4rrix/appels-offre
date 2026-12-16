"""Paiement en ligne par Papi.mg (https://docs.papi.mg) : lien de paiement heberge,
notification signee, releve du statut.

Le client paie sur la page de Papi (MVola, Orange Money, Airtel Money, carte). Papi
previent par une notification envoyee UNE seule fois : le statut est donc aussi releve
au retour du client et par le planificateur (verifier_en_attente). Le paiement confirme,
l'abonnement est cree et valide ; une confirmation rejouee ne credite pas deux fois.
"""

import hashlib
import hmac
import logging
import secrets
import time
from datetime import timedelta

import requests
from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.offres.models import Abonnement, Paiement

log = logging.getLogger(__name__)

#: Duree de validite d'un lien (heures ; Papi : 1 par defaut, 596 au plus).
VALIDITE_HEURES = 24
#: Ecart toléré entre l'horodatage d'une notification et notre horloge (doc Papi : 300 s).
TOLERANCE_S = 300
MINIMUM_AR = 300


class ErreurPapi(Exception):
    """Papi injoignable ou requete refusee : message lisible pour l'utilisateur."""


def actif() -> bool:
    return bool(settings.PAPI_TOKEN)


def _appel(methode: str, chemin: str, **options):
    try:
        reponse = requests.request(methode, f"{settings.PAPI_URL}{chemin}", timeout=20,
                                   headers={"Token": settings.PAPI_TOKEN}, **options)
    except requests.RequestException as exc:
        raise ErreurPapi("Le service de paiement ne répond pas. Réessayez dans un instant.") from exc
    if reponse.status_code == 404:
        return None
    try:
        corps = reponse.json()
    except ValueError:
        corps = {}
    if reponse.status_code >= 400:
        log.warning("Papi %s %s : %s %s", methode, chemin, reponse.status_code, corps)
        raise ErreurPapi("Le service de paiement a refusé la demande. Réessayez ou contactez-nous.")
    return corps.get("data") or {}


def statut(reference: str) -> dict | None:
    """GET /payment-links/<reference> : linkStatus, paymentStatus, amount... None si inconnu."""
    return _appel("GET", f"/payment-links/{reference}")


def creer(user, plan) -> Paiement:
    """Lien de paiement du plan. Un lien encore valide pour le meme plan est repris."""
    if not actif():
        raise ErreurPapi("Le paiement en ligne n'est pas disponible.")
    montant = plan.prix_ariary
    if montant < MINIMUM_AR:
        raise ErreurPapi(f"Ce plan coûte moins de {MINIMUM_AR} Ar, le minimum de Papi : il ne peut pas être payé.")
    maintenant = timezone.now()
    encours = (Paiement.objects.filter(user=user, plan=plan, montant=montant, statut=Paiement.ATTENTE,
                                       expire_le__gt=maintenant + timedelta(minutes=10)).first())
    # Reprise d'un lien encore ouvert, mais pas d'un lien deja paye dont la notification
    # manque : il serait paye deux fois. Le releve active au passage l'abonnement.
    if encours and verifier(encours).statut == Paiement.ATTENTE:
        return encours
    reference = f"LC{user.pk}-{secrets.token_hex(5)}"
    corps = {
        "amount": montant,
        "reference": reference,
        "clientName": (user.get_full_name() or user.email)[:100],
        "description": f"Label Collectes : abonnement {plan.nom}"[:255],
        "successUrl": f"{settings.FRONTEND_URL}/abonnement/paiement?ref={reference}",
        "failureUrl": f"{settings.FRONTEND_URL}/abonnement/paiement?ref={reference}",
        "validDuration": VALIDITE_HEURES,
        "payerEmail": user.email,
    }
    if settings.PAPI_NOTIFICATION_URL:
        corps["notificationUrl"] = settings.PAPI_NOTIFICATION_URL
    lien = _appel("POST", "/payment-links", json=corps)
    if not lien or not lien.get("paymentLink"):
        raise ErreurPapi("Le service de paiement n'a pas fourni de lien. Réessayez.")
    return Paiement.objects.create(
        user=user, plan=plan, reference=reference, montant=montant, lien=lien["paymentLink"],
        jeton=lien.get("notificationToken") or "",
        expire_le=maintenant + timedelta(hours=VALIDITE_HEURES))


def signature_valide(entete: str, corps: bytes, maintenant: float | None = None) -> bool:
    """X-Papi-Signature: t=<secondes>,v1=<hex> ; v1 = HMAC-SHA256(secret, "t." + corps brut)."""
    if not settings.PAPI_SECRET or not entete:
        return False
    morceaux = dict(p.strip().split("=", 1) for p in entete.split(",") if "=" in p)
    t, v1 = morceaux.get("t", ""), morceaux.get("v1", "")
    if not t.isdigit() or not v1:
        return False
    if abs((maintenant if maintenant is not None else time.time()) - int(t)) > TOLERANCE_S:
        return False
    attendu = hmac.new(settings.PAPI_SECRET.encode(), t.encode() + b"." + corps, hashlib.sha256).hexdigest()
    return hmac.compare_digest(attendu, v1.lower())


def confirmer(paiement_id: int, donnees: dict) -> Paiement:
    """Applique un statut Papi (notification signee ou GET). Idempotent : verrou sur la ligne,
    un paiement deja paye ne cree pas un second abonnement."""
    with transaction.atomic():
        p = Paiement.objects.select_for_update().get(pk=paiement_id)
        if p.statut == Paiement.PAYE:
            return p
        # La notification n'a pas de linkStatus : paymentStatus SUCCESS y vaut paiement fait.
        lien = donnees.get("linkStatus") or ("PAID" if donnees.get("paymentStatus") == "SUCCESS" else "")
        p.methode = donnees.get("paymentMethod") or p.methode
        p.detail = (donnees.get("message") or "")[:255]
        if lien == "PAID" and donnees.get("paymentStatus") == "SUCCESS":
            if int(float(donnees.get("amount") or 0)) < p.montant:
                p.statut, p.detail = Paiement.ECHEC, f"Montant reçu inférieur à {p.montant} Ar."
                log.error("Papi %s : montant %s < %s", p.reference, donnees.get("amount"), p.montant)
            else:
                abonnement = Abonnement.objects.create(user=p.user, plan=p.plan)
                abonnement.valider(None)
                p.abonnement, p.statut, p.paye_le = abonnement, Paiement.PAYE, timezone.now()
                p.papi_reference = donnees.get("papiPaymentReference") or donnees.get("paymentReference") or ""
                if donnees.get("fee") is not None:
                    p.frais = int(float(donnees["fee"]))
        elif lien in ("EXPIRED", "DISABLED"):
            p.statut = Paiement.EXPIRE
        # ACTIVE + FAILED : le client peut reessayer sur le meme lien, on reste en attente.
        p.save()
        return p


def verifier(paiement: Paiement) -> Paiement:
    """Releve le statut chez Papi pour un paiement en attente."""
    if paiement.statut != Paiement.ATTENTE or not actif():
        return paiement
    donnees = statut(paiement.reference)
    return confirmer(paiement.pk, donnees) if donnees else paiement


def verifier_en_attente() -> int:
    """Rattrapage (planificateur) : une notification perdue ne laisse pas un client paye sans
    abonnement. Rend le nombre de paiements releves."""
    if not actif():
        return 0
    lot = Paiement.objects.filter(statut=Paiement.ATTENTE,
                                  cree_le__gte=timezone.now() - timedelta(hours=VALIDITE_HEURES + 24))
    n = 0
    for p in lot:
        try:
            verifier(p)
            n += 1
        except ErreurPapi as exc:
            log.warning("Papi : %s non releve (%s)", p.reference, exc)
    return n
