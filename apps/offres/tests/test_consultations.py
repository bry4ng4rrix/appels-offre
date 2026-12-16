"""Annonces officielles en libre accès ; les abonnements vendent des emails d'alertes."""

import json
from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.offres.models import Consultation, Offre
from apps.offres.tests.outils import connecter, poster_json


def offres(n):
    return [Offre.objects.create(id=f"t-{i}", source="test", titre=f"Offre {i}",
                                 lien=f"https://exemple.org/{i}") for i in range(n)]


class Ouverture(TestCase):

    def test_libre_et_notee_une_fois_par_jour(self):
        user = connecter(self.client, admin=False)
        lot = offres(15)
        for o in lot + lot[:1]:
            r = self.client.post(reverse("api-v1-consulter", args=[o.pk]))
            self.assertEqual(r.json(), {"lien": o.lien})
        self.assertEqual(Consultation.objects.filter(user=user).count(), 15)


class Abonnements(TestCase):
    """Plans de la migration 0029 : Standard (lot de 10 emails), Mensuel (un email par jour, un mois)."""

    def setUp(self):
        from apps.offres.models import Plan
        self.user = connecter(self.client, admin=False)
        self.standard = Plan.objects.get(nom="Standard")
        self.mensuel = Plan.objects.get(nom="Mensuel")

    def demander(self, plan):
        return poster_json(self.client, reverse("api-v1-abonnements"), {"plan": plan.pk})

    def emails(self):
        return self.client.get(reverse("api-v1-abonnements")).json()["emails"]

    def demander_et_valider(self, plan):
        from apps.offres.models import Abonnement
        self.assertEqual(self.demander(plan).status_code, 201)
        demande = Abonnement.objects.get(user=self.user, plan=plan)
        self.assertEqual(self.emails()["lots"], 0)  # rien avant validation
        demande.valider(self.user)
        return demande

    def test_lot_de_10_emails(self):
        self.demander_et_valider(self.standard)
        self.assertEqual((self.emails()["lots"], self.emails()["gratuits"]), (10, 3))

    def test_mensuel_un_mois_calendaire(self):
        demande = self.demander_et_valider(self.mensuel)
        self.assertIsNotNone(self.emails()["par_jour_jusqu_au"])
        for debut, jours in ((date(2026, 1, 15), 31), (date(2026, 4, 1), 30), (date(2026, 2, 3), 28)):
            self.assertEqual((self.mensuel.fin_depuis(debut) - debut).days + 1, jours)
        self.assertEqual(demande.emails_restants, 0)

    def test_une_seule_demande_en_attente(self):
        from apps.offres.models import Abonnement
        self.demander(self.standard)
        self.assertEqual(self.demander(self.mensuel).status_code, 409)
        self.assertEqual(Abonnement.objects.filter(user=self.user).count(), 1)


class GestionAbonnements(TestCase):
    """Abonnements (ADMIN, par l'API) : valider ou refuser les demandes, gérer les plans."""

    def setUp(self):
        from django.contrib.auth import get_user_model
        from apps.offres.models import Abonnement, Plan
        self.membre = get_user_model().objects.create_user("client", email="client@exemple.org")
        self.mensuel = Plan.objects.get(nom="Mensuel")
        self.demande = Abonnement.objects.create(user=self.membre, plan=self.mensuel)

    def decider(self, demande, action):
        return self.client.post(f"/api/v1/admin/abonnements/{demande.pk}/{action}/")

    def test_reservee_aux_admins(self):
        connecter(self.client, admin=False)
        self.assertEqual(self.client.get("/api/v1/admin/abonnements/").status_code, 403)
        self.assertEqual(self.decider(self.demande, "valider").status_code, 403)

    def test_valider_puis_refuser(self):
        from apps.offres.models import Abonnement
        admin = connecter(self.client)
        page = self.client.get("/api/v1/admin/abonnements/").json()
        self.assertEqual(page["en_attente"], 1)
        self.assertIn("client@exemple.org", str(page["resultats"]))
        self.assertEqual(self.decider(self.demande, "valider").status_code, 200)
        self.demande.refresh_from_db()
        self.assertEqual((self.demande.statut, self.demande.valide_par), (Abonnement.VALIDE, admin))
        self.assertIsNotNone(self.demande.fin)
        # Deja traitee : ni revalidee ni refusee.
        self.assertEqual(self.decider(self.demande, "refuser").status_code, 404)
        autre = Abonnement.objects.create(user=self.membre, plan=self.mensuel)
        self.decider(autre, "refuser")
        autre.refresh_from_db()
        self.assertEqual(autre.statut, Abonnement.REFUSE)
        refusees = self.client.get("/api/v1/admin/abonnements/?statut=refuse").json()["resultats"]
        self.assertEqual([a["statut"] for a in refusees], ["refuse"])

    def test_creer_et_modifier_un_plan(self):
        from apps.offres.models import Plan
        connecter(self.client)
        cree = poster_json(self.client, "/api/v1/admin/plans/", {
            "nom": "Annuel", "prix": 100, "emails": 1, "par_jour": True, "duree_jours": 365, "actif": True})
        self.assertEqual(cree.status_code, 201, cree.content)
        self.assertTrue(Plan.objects.filter(nom="Annuel", duree_jours=365, actif=True).exists())
        url = f"/api/v1/admin/plans/{self.mensuel.pk}/"
        corps = {"nom": "Mensuel", "prix": 14, "emails": 0, "par_jour": True, "duree_jours": 30, "actif": False}
        refus = self.client.put(url, json.dumps(corps), content_type="application/json")
        self.assertEqual(refus.status_code, 400)
        self.mensuel.refresh_from_db()
        self.assertEqual(self.mensuel.prix, Decimal("13.00"))  # 0 email refuse : rien n'est enregistre
        trop_bas = self.client.put(url, json.dumps(corps | {"emails": 1, "prix": 0.04}), content_type="application/json")
        self.assertEqual(trop_bas.status_code, 400)  # 200 Ar : sous le minimum de Papi
        ok = self.client.put(url, json.dumps(corps | {"emails": 1}), content_type="application/json")
        self.assertEqual(ok.status_code, 200, ok.content)
        self.mensuel.refresh_from_db()
        self.assertEqual((self.mensuel.prix, self.mensuel.actif), (Decimal(14), False))

    def test_supprimer_un_plan(self):
        from apps.offres.models import Plan
        connecter(self.client)
        neuf = Plan.objects.create(nom="Essai", prix=2)
        self.assertEqual(self.client.delete(f"/api/v1/admin/plans/{neuf.pk}/").status_code, 200)
        self.assertFalse(Plan.objects.filter(pk=neuf.pk).exists())
        # Mensuel a une demande (setUp) : retire de l'offre, pas supprime.
        r = self.client.delete(f"/api/v1/admin/plans/{self.mensuel.pk}/")
        self.assertEqual(r.status_code, 200)
        self.mensuel.refresh_from_db()
        self.assertFalse(self.mensuel.actif)
        connecter(self.client, admin=False)
        self.assertEqual(self.client.delete(f"/api/v1/admin/plans/{self.mensuel.pk}/").status_code, 403)


class Utilisateurs(TestCase):
    """Page admin Utilisateurs : statut des comptes, suspendre, supprimer."""

    def setUp(self):
        from django.contrib.auth import get_user_model
        self.membre = get_user_model().objects.create_user("client", email="client@exemple.org")

    def test_reservee_aux_admins(self):
        connecter(self.client, admin=False)
        self.assertEqual(self.client.get("/api/v1/admin/utilisateurs/").status_code, 403)
        self.assertEqual(self.client.post(f"/api/v1/admin/utilisateurs/{self.membre.pk}/suspendre/").status_code, 403)

    def test_lister_suspendre_supprimer(self):
        from django.contrib.auth import get_user_model
        admin = connecter(self.client)
        ligne = self.client.get("/api/v1/admin/utilisateurs/?q=client").json()["resultats"]
        self.assertEqual([(u["email"], u["actif"], u["emails"]["gratuits"], u["abonnement"]) for u in ligne],
                         [("client@exemple.org", True, 3, None)])
        url = f"/api/v1/admin/utilisateurs/{self.membre.pk}/"
        self.assertFalse(self.client.post(url + "suspendre/").json()["actif"])
        self.assertEqual(self.client.get("/api/v1/admin/utilisateurs/?statut=suspendus").json()["resultats"][0]["id"],
                         self.membre.pk)
        self.assertTrue(self.client.post(url + "suspendre/").json()["actif"])  # reactive
        # Ni soi-meme ni un autre admin.
        self.assertEqual(self.client.delete(f"/api/v1/admin/utilisateurs/{admin.pk}/").status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(get_user_model().objects.filter(pk=self.membre.pk).exists())


class Publicite(TestCase):
    """Parametres > Publicite : Google Ads, AdSense, bandeau ; lus par toutes les pages (reference)."""

    URL = "/api/v1/admin/parametres/publicite/"

    def test_reservee_aux_admins(self):
        connecter(self.client, admin=False)
        self.assertEqual(poster_json(self.client, self.URL, {"bandeau_actif": False}).status_code, 403)

    def test_regler_puis_lire(self):
        connecter(self.client)
        self.assertEqual(poster_json(self.client, self.URL, {"google_ads_id": "123"}).status_code, 400)
        self.assertEqual(poster_json(self.client, self.URL, {"adsense_client": "pub-1"}).status_code, 400)
        self.assertEqual(poster_json(self.client, self.URL, {"bandeau_actif": True}).status_code, 400)  # sans texte
        self.assertEqual(poster_json(self.client, self.URL, {"bandeau_lien": "javascript:alert(1)"}).status_code, 400)
        ok = poster_json(self.client, self.URL, {
            "google_ads_id": "AW-123456789", "google_ads_inscription": "AbC-12_x",
            "adsense_client": "ca-pub-1234567890123456",
            "bandeau_actif": True, "bandeau_texte": "Offre de lancement", "bandeau_lien": "/abonnement"})
        self.assertEqual(ok.status_code, 200, ok.content)
        pub = self.client.get("/api/v1/reference/").json()["publicite"]
        self.assertEqual((pub["google_ads_id"], pub["bandeau_texte"], pub["google_ads_paiement"]),
                         ("AW-123456789", "Offre de lancement", ""))
        self.assertEqual(self.client.get("/api/v1/admin/parametres/").json()["publicite"]["adsense_client"],
                         "ca-pub-1234567890123456")
