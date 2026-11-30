"""Collecte automatique : le traitement complet à intervalle régulier.

    manage.py planifier                 tourne en continu ; heure reglee dans l'onglet Parametres
    manage.py planifier --heure 01:30   heure imposee, ignore le reglage de l'ecran
    manage.py planifier --une-fois      un passage maintenant puis s'arrete (cron, systemd)

L'heure est relue en base chaque minute : la changer a l'ecran prend effet sans
redemarrer le planificateur. Chaque passage est une Tache comme celles des
boutons : barre de progression, journal, historique marque "auto".

Le planificateur redemarre avec Docker (ou le VPS) : a chaque tour, il reprend
aussi la tache qu'un redemarrage a coupee, la ou elle s'etait arretee.
"""

import subprocess
import sys
import time
from datetime import datetime, timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.offres.models import Parametres, Tache
from apps.offres.services import papi
from apps.offres.services.taches import DejaEnCours, demarrer, prochaine_execution, reprendre


class Command(BaseCommand):
    help = "Lance le traitement complet selon l'intervalle réglé dans l'onglet Paramètres."

    def add_arguments(self, parser):
        parser.add_argument("--heure", help="HH:MM, heure locale imposee (sinon : onglet Parametres)")
        parser.add_argument("--une-fois", action="store_true",
                            help="un passage maintenant, attend sa fin, puis s'arrete")

    def handle(self, *args, **o):
        self.heure_imposee = None
        if o["heure"]:
            try:
                self.heure_imposee = datetime.strptime(o["heure"], "%H:%M").time()
            except ValueError:
                raise CommandError(f"Heure illisible : {o['heure']!r}. Attendu HH:MM, ex. 06:00.")
        if o["une_fois"]:
            lance = self.passage()
            if lance:
                tache, processus = lance
                code = processus.wait()
                tache.refresh_from_db()
                self.stdout.write(f"Passage termine (code {code}) : {tache.detail}")
            return

        self.cible, self.cible_nuit, self.processus = None, None, []
        self.stdout.write(f"Planificateur actif ({settings.TIME_ZONE}).")
        while True:
            try:
                attente = self.tour()
            except Exception as exc:
                # Base injoignable : on reessaie dans une minute plutot que de tomber.
                self.stderr.write(f"Planificateur : {exc}")
                attente = 60
            time.sleep(attente)

    def tour(self) -> float:
        """Un tour de boucle : lance le passage si l'heure est venue, relit
        l'heure reglee, signale sa presence. Rend l'attente avant le suivant."""
        maintenant = timezone.localtime()
        # Recolte les passages termines (sinon ils resteraient zombies).
        self.processus = [p for p in self.processus if p.poll() is None]
        parametres = Parametres.charger()
        # "Tout suspendre" dans l'interface, ou le week-end : ni reprise automatique ni passage.
        weekend = parametres.pause_weekend
        suspendus = parametres.automatismes_suspendus or (weekend and maintenant.weekday() >= 5)
        if not suspendus:
            self.reprendre_interrompue()
        if self.cible and maintenant >= self.cible:
            self.cible = None
            if suspendus:
                self.stdout.write("Passage ignore : automatismes suspendus (interface ou week-end).")
            else:
                self.passage()
            maintenant = timezone.localtime()

        # Organisation de nuit, une fois par jour. Si une autre tache tourne a
        # l'heure dite, elle part des que la place est libre (essai chaque minute).
        nuit = getattr(self, "cible_nuit", None)
        if nuit and maintenant >= nuit and (suspendus or self.nuit()):
            nuit = None
        if nuit is None or nuit > maintenant:
            prochaine = prochaine_execution(maintenant, parametres.heure_nuit, weekend)
            if prochaine != nuit:
                self.stdout.write(f"Prochaine organisation de nuit : {prochaine:%Y-%m-%d %H:%M}.")
            nuit = prochaine
        self.cible_nuit = nuit

        # Email du jour des utilisateurs, a l'heure reglee : sous-processus, l'envoi SMTP
        # ne bloque pas la boucle. Pas de pause du week-end : chacun choisit ses jours.
        envoi = getattr(self, "cible_alertes", None)
        if envoi and maintenant >= envoi and not parametres.automatismes_suspendus:
            self.emails_du_jour()
        if envoi is None or maintenant >= envoi or envoi.time() != parametres.heure_alertes:
            self.cible_alertes = prochaine_execution(maintenant, parametres.heure_alertes)

        # Paiements Papi : la notification n'est envoyee qu'une fois. Meme le week-end ou
        # automatismes suspendus : ce sont des clients qui ont paye, pas la collecte.
        if maintenant >= getattr(self, "paiements_le", maintenant):
            self.paiements_le = maintenant + timedelta(minutes=10)
            papi.verifier_en_attente()

        Parametres.objects.filter(pk=parametres.pk).update(planificateur_vu_le=timezone.now())
        cible = prochaine_execution(maintenant, self.heure_imposee or parametres.intervalle_collecte, weekend)
        if cible != self.cible:
            self.cible = cible
            self.stdout.write(f"Prochain passage : {cible:%Y-%m-%d %H:%M}.")
        # Par tranches d'une minute au plus : un changement d'heure a l'ecran,
        # ou une mise en veille de la machine, est pris en compte rapidement.
        delais = [(self.cible - maintenant).total_seconds()]
        if self.cible_nuit > maintenant:
            delais.append((self.cible_nuit - maintenant).total_seconds())
        return max(1.0, min(60.0, *delais))

    def emails_du_jour(self):
        """Lance `envoyer_alertes` sans l'attendre (recolte avec les autres processus)."""
        self.processus.append(subprocess.Popen(
            [sys.executable, str(settings.BASE_DIR / "manage.py"), "envoyer_alertes"]))
        self.stdout.write("Emails du jour lances.")

    def nuit(self) -> bool:
        """Lance l'organisation de nuit sans l'attendre. False si une tache occupe la place."""
        try:
            tache, processus = demarrer("nuit", automatique=True)
        except DejaEnCours as exc:
            if not getattr(self, "nuit_reportee", False):
                self.stdout.write(f"Organisation de nuit reportee : {exc.tache.libelle} en cours.")
            self.nuit_reportee = True
            return False
        self.nuit_reportee = False
        self.processus.append(processus)
        self.stdout.write(f"Organisation de nuit lancee (tache {tache.pk}).")
        return True

    def passage(self):
        """Lance le traitement complet SANS l'attendre : le planificateur
        continue ses tours (presence, reprises) pendant qu'il tourne."""
        try:
            tache, processus = demarrer("tout", automatique=True)
        except DejaEnCours as exc:
            self.stdout.write(f"Passage ignore : {exc.tache.libelle} deja en cours.")
            return None
        self.stdout.write(f"Passage lance (tache {tache.pk}, journal {tache.chemin_journal}).")
        getattr(self, "processus", []).append(processus)
        return tache, processus

    def reprendre_interrompue(self):
        """Une tache coupee par un redemarrage reprend la ou elle s'etait arretee."""
        if Tache.active():  # fait aussi passer "interrompue" une tache morte
            return
        tache = Tache.a_reprendre()
        if tache is None:
            return
        lance = reprendre(tache)
        if lance is None:
            self.stdout.write(f"Tache {tache.pk} abandonnee apres {tache.reprises} reprises.")
            return
        tache, processus = lance
        self.processus.append(processus)
        self.stdout.write(f"Reprise de la tache {tache.pk} ({tache.libelle}), "
                          f"reprise n°{tache.reprises}.")
