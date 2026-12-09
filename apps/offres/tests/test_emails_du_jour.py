"""Email du jour : jours choisis par l'utilisateur, plafonnes par son abonnement,
un email par jour au plus, contenu au choix (offres, echeances, fin d'abonnement)."""

import io
from datetime import datetime, time, timedelta
from decimal import Decimal
from unittest import mock
from zoneinfo import ZoneInfo

from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase
from django.utils import timezone

from apps.offres.models import (Abonnement, Consultation, Inscription, Notification, Offre, Parametres,
                                Plan, Preferences)
from apps.offres.services import alertes
from apps.offres.tests.test_api_app import Api

TZ = ZoneInfo("Indian/Antananarivo")


def a(jour, h=7):
    return datetime(jour.year, jour.month, jour.day, h, tzinfo=TZ)


class EmailDuJour(TestCase):

    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user("m", email="m@exemple.org")
        EmailAddress.objects.create(user=self.user, email="m@exemple.org", verified=True, primary=True)
        Preferences.objects.update_or_create(user=self.user, defaults={"jours_alertes": list(range(7))})
        Parametres.objects.update_or_create(pk=1, defaults={"alertes_sans_abonnement": 1})
        aujourd_hui = timezone.localdate()
        self.lundi = aujourd_hui + timedelta(days=(7 - aujourd_hui.weekday()) % 7)  # aujourd'hui ou apres
        self.mardi = self.lundi + timedelta(days=1)
        self.offre = Offre.objects.create(id="o1", source="test", titre="Pont", lien="https://e.org",
                                          date_limite=self.lundi + timedelta(days=2))

    def notifier(self):
        return Notification.objects.create(user=self.user, offre=self.offre, score=80)

    def test_quota_de_l_abonnement_et_un_email_par_jour(self):
        self.notifier()
        # Sans abonnement : 1 jour par semaine, le premier coche (lundi).
        self.assertEqual(alertes.envoyer_du_jour(a(self.mardi))["emails"], 0)
        self.assertEqual(alertes.envoyer_du_jour(a(self.lundi))["emails"], 1)
        self.assertIn("Pont", mail.outbox[0].body)
        self.assertIn("http://localhost:3000/offres/o1", mail.outbox[0].body)
        # Meme jour, nouvelle offre : pas de second email.
        Notification.objects.create(user=self.user, offre=Offre.objects.create(
            id="o2", source="test", titre="Route", lien="https://e.org"), score=70)
        self.assertEqual(alertes.envoyer_du_jour(a(self.lundi, 18))["emails"], 0)
        # Un plan a 5 jours : le mardi devient un jour d'envoi.
        plan = Plan.objects.create(nom="Pro", prix=Decimal(5), credits=10, alertes_par_semaine=5)
        Abonnement.objects.create(user=self.user, plan=plan).valider(None)
        self.assertEqual(alertes.jours_autorises(self.user), 5)
        self.assertEqual(alertes.envoyer_du_jour(a(self.mardi))["emails"], 1)
        self.assertIn("Route", mail.outbox[1].body)

    def test_essai_gratuit_tous_les_jours(self):
        Inscription.objects.create(user=self.user, essai_jusqu_au=timezone.localdate() + timedelta(days=13))
        self.assertEqual(alertes.jours_autorises(self.user), 7)
        self.assertEqual(alertes.jours_effectifs([6, 0, 3], 2), [0, 3])

    def test_contenu_au_choix_echeances_et_fin_d_abonnement(self):
        Preferences.objects.filter(user=self.user).update(alertes=["echeances", "abonnement"])
        Parametres.objects.update(alertes_sans_abonnement=7)
        self.notifier()  # offres pour vous non choisies : ne partent pas
        Consultation.objects.create(user=self.user, offre=self.offre, jour=timezone.localdate())
        plan = Plan.objects.create(nom="Court", prix=Decimal(1), credits=5, duree_jours=1)
        abo = Abonnement.objects.create(user=self.user, plan=plan)
        abo.valider(None)
        Abonnement.objects.filter(pk=abo.pk).update(fin=self.lundi + timedelta(days=1))
        self.assertEqual(alertes.envoyer_du_jour(a(self.lundi))["emails"], 1)
        corps = mail.outbox[0].body
        self.assertIn("annonce que vous avez consultée arrive à échéance", corps)
        self.assertIn("Votre abonnement « Court » arrive à échéance", corps)
        self.assertNotIn("OFFRES SÉLECTIONNÉES", corps)
        self.assertEqual(mail.outbox[0].subject, "[Label Collectes] Une annonce que vous avez consultée sera bientôt clôturée")
        self.assertEqual(Notification.objects.get().statut, Notification.EN_ATTENTE)
        # Rappels faits une fois : le lendemain, rien de neuf.
        self.assertEqual(alertes.envoyer_du_jour(a(self.mardi))["emails"], 0)

    def test_abonnement_deja_renouvele_pas_de_rappel(self):
        Preferences.objects.filter(user=self.user).update(alertes=["abonnement"])
        Parametres.objects.update(alertes_sans_abonnement=7)
        plan = Plan.objects.create(nom="Court", prix=Decimal(1), credits=5, duree_jours=30)
        for fin in (self.lundi + timedelta(days=1), self.lundi + timedelta(days=40)):
            abo = Abonnement.objects.create(user=self.user, plan=plan)
            abo.valider(None)
            Abonnement.objects.filter(pk=abo.pk).update(fin=fin)
        self.assertEqual(alertes.envoyer_du_jour(a(self.lundi))["emails"], 0)

    def test_offres_pour_vous_decochees_rien_a_preparer(self):
        Preferences.objects.filter(user=self.user).update(alertes=["echeances"])
        Parametres.objects.update(alertes_depuis=timezone.now() - timedelta(seconds=1))
        Offre.objects.create(id="o3", source="test", titre="Developpeur Python", lien="https://e.org")
        self.assertEqual(alertes.preparer(), 0)


class Reglages(Api):

    def test_profil_jours_plafonnes_par_l_abonnement(self):
        self.connecter_appli("client@exemple.org")
        lecture = self.appel("get", "/api/v1/profil/").json()["preferences"]
        self.assertEqual((lecture["jours_alertes"], lecture["alertes_quota"], lecture["heure_alertes"]),
                         ([0, 1, 2, 3, 4], 1, "07:00"))
        self.assertEqual(lecture["alertes"], ["offres", "echeances", "abonnement"])
        trop = self.appel("put", "/api/v1/profil/preferences/",
                          {"notifications": True, "seuil": 40, "jours_alertes": [0, 2], "alertes": ["offres"]})
        self.assertEqual(trop.status_code, 400)
        self.assertIn("décochez-en 1", str(trop.json()))
        ok = self.appel("put", "/api/v1/profil/preferences/",
                        {"notifications": True, "seuil": 40, "jours_alertes": [2], "alertes": ["offres"]})
        self.assertEqual(ok.status_code, 200, ok.content)
        prefs = Preferences.objects.get(user__email="client@exemple.org")
        self.assertEqual((prefs.jours_alertes, prefs.alertes), ([2], ["offres"]))

    def test_admin_regle_plans_heure_et_quota_sans_abonnement(self):
        self.connecter_appli("chef@exemple.org", admin=True)
        r = self.appel("post", "/api/v1/admin/plans/", {"nom": "Pro", "prix": 9, "credits": 30, "par_jour": True,
                                                         "duree_jours": 30, "actif": True, "alertes_par_semaine": 5})
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(Plan.objects.get(nom="Pro").alertes_par_semaine, 5)
        self.assertEqual(self.appel("post", "/api/v1/admin/plans/", {
            "nom": "X", "prix": 1, "credits": 1, "alertes_par_semaine": 8}).status_code, 400)
        r = self.appel("post", "/api/v1/admin/parametres/email/",
                       {"heure_alertes": "06:30", "alertes_sans_abonnement": 2})
        self.assertEqual(r.status_code, 200, r.content)
        reglages = Parametres.charger()
        self.assertEqual((reglages.heure_alertes, reglages.alertes_sans_abonnement), (time(6, 30), 2))
        email = self.appel("get", "/api/v1/admin/parametres/").json()["email"]
        self.assertEqual((email["heure_alertes"], email["alertes_sans_abonnement"]), ("06:30", 2))


class Planificateur(TestCase):

    def test_email_du_jour_lance_a_l_heure_reglee(self):
        from apps.offres.management.commands.planifier import Command
        Parametres.objects.update_or_create(pk=1, defaults={"heure_alertes": time(7, 0), "intervalle_collecte": 6})
        cmd = Command(stdout=io.StringIO())
        cmd.heure_imposee, cmd.cible, cmd.processus = None, None, []
        cmd.passage, cmd.nuit, cmd.emails_du_jour = mock.Mock(), mock.Mock(return_value=True), mock.Mock()
        jour = datetime(2026, 11, 18, tzinfo=TZ)  # un mercredi
        for h, m in ((6, 59), (7, 0), (7, 1)):
            with mock.patch("django.utils.timezone.localtime", return_value=jour.replace(hour=h, minute=m)):
                cmd.tour()
        cmd.emails_du_jour.assert_called_once()
        self.assertEqual(cmd.cible_alertes, jour.replace(hour=7) + timedelta(days=1))
