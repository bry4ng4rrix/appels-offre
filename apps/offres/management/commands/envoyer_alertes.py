"""Email du jour des utilisateurs (offres pour vous, échéances, fin d'abonnement).

    manage.py envoyer_alertes

Lancée chaque jour par le planificateur à l'heure réglée (Paramètres > Email).
Chaque utilisateur reçoit au plus un email par jour, ses jours d'envoi seulement :
la relancer à la main le même jour n'envoie rien en double.
"""

from django.core.management.base import BaseCommand

from apps.offres.services import alertes


class Command(BaseCommand):
    help = "Prépare les alertes et envoie l'email du jour aux utilisateurs concernés."

    def handle(self, *args, **o):
        bilan = alertes.traiter()
        self.stdout.write(f"{bilan['creees']} notification(s) créée(s), {bilan['emails']} email(s) "
                          f"envoyé(s) ({bilan['offres']} offre(s)), {bilan['echecs']} échec(s).")
