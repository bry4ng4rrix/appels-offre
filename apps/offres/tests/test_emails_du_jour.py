"""Email du jour : jours choisis par l'utilisateur, payes par l'essai (N emails), un lot ou
un abonnement au jour ; un email par jour au plus, contenu au choix (offres, echeances, fin d'abonnement)."""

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

from apps.offres.models import Abonnement, Consultation, Notification, Offre, Parametres, Plan, Preferences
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
        Parametres.objects.update_or_create(pk=1, defaults={"emails_gratuits": 1})
        aujourd_hui = timezone.localdate()
        self.lundi = aujourd_hui + timedelta(days=(7 - aujourd_hui.weekday()) % 7)  # aujourd'hui ou apres
        self.mardi = self.lundi + timedelta(days=1)
        self.offre = Offre.objects.create(id="o1", source="test", titre="Pont", lien="https://e.org",
                                          date_limite=self.lundi + timedelta(days=2))

    def notifier(self):
        return Notification.objects.create(user=self.user, offre=self.offre, score=80)

    def route(self, n=2):
        return Notification.objects.create(user=self.user, offre=Offre.objects.create(
            id=f"o{n}", source="test", titre=f"Route {n}", lien="https://e.org"), score=70)

    def test_essai_puis_lot_puis_rien(self):
        self.notifier()
        Preferences.objects.filter(user=self.user).update(jours_alertes=[0, 1])
        # Essai : 1 email offert (reglage), un jour coche.
        self.assertEqual(alertes.envoyer_du_jour(a(self.lundi + timedelta(days=2)))["emails"], 0)  # mercredi
        self.assertEqual(alertes.envoyer_du_jour(a(self.lundi))["emails"], 1)
        self.assertIn("Pont", mail.outbox[0].body)
        self.assertIn("http://localhost:3000/offres/o1", mail.outbox[0].body)
        # Meme jour, nouvelle offre : pas de second email.
        self.route()
        self.assertEqual(alertes.envoyer_du_jour(a(self.lundi, 18))["emails"], 0)
        # Essai epuise : rien le mardi, les offres attendent.
        self.assertEqual(alertes.envoyer_du_jour(a(self.mardi))["emails"], 0)
        # Un lot de 1 email : il paie le mardi suivant, puis plus rien.
        plan = Plan.objects.create(nom="Lot", prix=Decimal(1), emails=1)
        lot = Abonnement.objects.create(user=self.user, plan=plan)
        lot.valider(None)
        self.assertEqual(alertes.envoyer_du_jour(a(self.mardi))["emails"], 1)
        self.assertIn("Route", mail.outbox[1].body)
        lot.refresh_from_db()
        self.assertEqual(lot.emails_restants, 0)
        self.route(3)
        self.assertEqual(alertes.envoyer_du_jour(a(self.mardi + timedelta(days=6)))["emails"], 0)
        self.assertEqual(Preferences.objects.get(user=self.user).emails_gratuits_envoyes, 1)

    def test_abonnement_au_jour_un_email_chaque_jour_sans_decompte(self):
        Parametres.objects.update(emails_gratuits=0)
        plan = Plan.objects.create(nom="Jour", prix=Decimal(13), par_jour=True, duree_jours=365)
        Abonnement.objects.create(user=self.user, plan=plan).valider(None)
        for i in range(3):
            self.route(10 + i)
            self.assertEqual(alertes.envoyer_du_jour(a(self.lundi + timedelta(days=i)))["emails"], 1)
        self.assertEqual(Preferences.objects.get(user=self.user).emails_gratuits_envoyes, 0)

    def test_emails_restants_suit_chaque_abonnement(self):
        Parametres.objects.update(emails_gratuits=3)
        self.assertEqual(alertes.emails_restants(self.user, jour=self.lundi), 3)  # essai
        lot = Plan.objects.create(nom="Standard", prix=Decimal(1), emails=5)
        Abonnement.objects.create(user=self.user, plan=lot).valider(None)
        self.assertEqual(alertes.emails_restants(self.user, jour=self.lundi), 8)  # 5 du lot + 3 d'essai
        # L'email part : paye par le lot, il le dit, et le compteur baisse.
        self.notifier()
        self.assertEqual(alertes.envoyer_du_jour(a(self.lundi))["emails"], 1)
        self.assertIn("Il vous reste 7 emails d'alertes", mail.outbox[0].body)
        self.assertEqual(alertes.emails_restants(self.user, jour=self.lundi), 7)
        # Au jour pendant 30 jours : les jours restants s'ajoutent, le lot est garde pour apres.
        jour = Plan.objects.create(nom="Mensuel", prix=Decimal(13), par_jour=True, duree_jours=30)
        mensuel = Abonnement.objects.create(user=self.user, plan=jour)
        mensuel.valider(None)
        jours = (mensuel.fin - self.lundi).days  # aujourd'hui deja servi
        self.assertEqual(alertes.emails_restants(self.user, jour=self.lundi), jours + 4 + 3)
        # Admin : sans limite.
        self.user.is_staff = True
        self.user.save()
        self.assertIsNone(alertes.emails_restants(self.user, jour=self.lundi))

    def test_dernier_email_le_dit(self):
        self.notifier()  # essai : 1 email (setUp)
        self.assertEqual(alertes.envoyer_du_jour(a(self.lundi))["emails"], 1)
        self.assertIn("C'était votre dernier email d'alertes", mail.outbox[0].body)

    def test_contenu_au_choix_echeances_et_fin_d_abonnement(self):
        Preferences.objects.filter(user=self.user).update(alertes=["echeances", "abonnement"])
        self.notifier()  # offres pour vous non choisies : ne partent pas
        Consultation.objects.create(user=self.user, offre=self.offre, jour=timezone.localdate())
        plan = Plan.objects.create(nom="Court", prix=Decimal(1), par_jour=True, duree_jours=1)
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
        plan = Plan.objects.create(nom="Court", prix=Decimal(1), par_jour=True, duree_jours=30)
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

    def test_profil_jours_libres(self):
        self.connecter_appli("client@exemple.org")
        lecture = self.appel("get", "/api/v1/profil/").json()["preferences"]
        self.assertEqual((lecture["jours_alertes"], lecture["heure_alertes"]), ([0, 1, 2, 3, 4], "07:00"))
        self.assertEqual(lecture["alertes"], ["offres", "echeances", "abonnement"])
        ok = self.appel("put", "/api/v1/profil/preferences/",
                        {"notifications": True, "seuil": 40, "jours_alertes": [2, 6], "alertes": ["offres"]})
        self.assertEqual(ok.status_code, 200, ok.content)
        prefs = Preferences.objects.get(user__email="client@exemple.org")
        self.assertEqual((prefs.jours_alertes, prefs.alertes), ([2, 6], ["offres"]))

    def test_admin_regle_plans_heure_et_emails_d_essai(self):
        self.connecter_appli("chef@exemple.org", admin=True)
        r = self.appel("post", "/api/v1/admin/plans/", {"nom": "Pro", "prix": 9, "emails": 12, "actif": True})
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual((Plan.objects.get(nom="Pro").emails, r.json()["prix_email"]), (12, 0.75))
        self.assertEqual(self.appel("post", "/api/v1/admin/plans/", {
            "nom": "X", "prix": 1, "emails": 0}).status_code, 400)
        r = self.appel("post", "/api/v1/admin/parametres/email/", {"heure_alertes": "06:30", "emails_gratuits": 5})
        self.assertEqual(r.status_code, 200, r.content)
        reglages = Parametres.charger()
        self.assertEqual((reglages.heure_alertes, reglages.emails_gratuits), (time(6, 30), 5))
        email = self.appel("get", "/api/v1/admin/parametres/").json()["email"]
        self.assertEqual((email["heure_alertes"], email["emails_gratuits"]), ("06:30", 5))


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
