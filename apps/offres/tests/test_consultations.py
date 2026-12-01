"""Credits : essai gratuit illimite de 14 jours, puis seuls les abonnements ouvrent les annonces."""

import json
from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.offres.models import Consultation, Inscription, Offre
from apps.offres.tests.outils import connecter, poster_json


def offres(n):
    return [Offre.objects.create(id=f"t-{i}", source="test", titre=f"Offre {i}",
                                 lien=f"https://exemple.org/{i}") for i in range(n)]


class Limite(TestCase):

    def consulter(self, offre):
        return self.client.post(reverse("api-v1-consulter", args=[offre.pk]))

    def test_essai_illimite_puis_refus_une_fois_fini(self):
        user = connecter(self.client, admin=False)
        essai = Inscription.objects.create(user=user, essai_jusqu_au=timezone.localdate())
        lot = offres(15)
        for o in lot[:-1]:
            self.assertEqual(self.consulter(o).json()["lien"], o.lien)
        essai.essai_jusqu_au = timezone.localdate() - timedelta(days=1)
        essai.save()
        self.assertEqual(self.consulter(lot[0]).json()["lien"], lot[0].lien)  # deja ouverte aujourd'hui : gratuite
        refus = self.consulter(lot[-1])
        self.assertEqual(refus.status_code, 402)
        self.assertEqual(refus.json()["code"], "credits_epuises")
        self.assertEqual(Consultation.objects.filter(user=user).count(), 14)

    def test_sans_essai_ni_plan_aucun_credit(self):
        user = connecter(self.client, admin=False)
        self.assertEqual(Consultation.restantes(user), 0)
        self.assertFalse(Consultation.debiter(user, offres(1)[0]))

    def test_credits_illimites_pendant_l_essai(self):
        user = connecter(self.client, admin=False)
        Inscription.objects.create(user=user, essai_jusqu_au=timezone.localdate() + timedelta(days=13))
        self.assertTrue(self.consulter(offres(1)[0]).json()["credits"]["illimites"])

    def test_admin_sans_limite(self):
        connecter(self.client)
        for o in offres(11):
            self.assertEqual(self.consulter(o).json()["lien"], o.lien)
        self.assertFalse(Consultation.objects.exists())


class Abonnements(TestCase):
    """Plans de la migration 0022 : Standard (lot de 20), Mensuel (+50/jour, 30 j)."""

    def setUp(self):
        from apps.offres.models import Plan
        self.user = connecter(self.client, admin=False)
        self.standard = Plan.objects.get(nom="Standard")
        self.mensuel = Plan.objects.get(nom="Mensuel")

    def demander(self, plan):
        return poster_json(self.client, reverse("api-v1-abonnements"), {"plan": plan.pk})

    def demander_et_valider(self, plan):
        from apps.offres.models import Abonnement
        self.assertEqual(self.demander(plan).status_code, 201)
        demande = Abonnement.objects.get(user=self.user, plan=plan)
        self.assertEqual(demande.statut, Abonnement.EN_ATTENTE)
        self.assertEqual(Consultation.restantes(self.user), 0)  # rien avant validation
        demande.valider(self.user)
        return demande

    def test_lot_decompte_une_annonce_a_la_fois(self):
        lot = self.demander_et_valider(self.standard)
        self.assertEqual(Consultation.restantes(self.user), 20)
        for o in offres(3):
            self.assertTrue(Consultation.debiter(self.user, o))
        lot.refresh_from_db()
        self.assertEqual(lot.credits_restants, 17)
        self.assertEqual(Consultation.restantes(self.user), 17)

    def test_plan_par_jour_donne_le_quota(self):
        demande = self.demander_et_valider(self.mensuel)
        self.assertEqual(Consultation.restantes(self.user), 50)
        self.assertEqual((demande.fin - demande.debut).days, 29)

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
        self.assertEqual(Consultation.restantes(self.membre), 50)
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
            "nom": "Annuel", "prix": 100, "credits": 100, "par_jour": True, "duree_jours": 365, "actif": True})
        self.assertEqual(cree.status_code, 201, cree.content)
        self.assertTrue(Plan.objects.filter(nom="Annuel", duree_jours=365, actif=True).exists())
        url = f"/api/v1/admin/plans/{self.mensuel.pk}/"
        corps = {"nom": "Mensuel", "prix": 14, "credits": 0, "par_jour": True, "duree_jours": 30, "actif": False}
        refus = self.client.put(url, json.dumps(corps), content_type="application/json")
        self.assertEqual(refus.status_code, 400)
        self.mensuel.refresh_from_db()
        self.assertEqual(self.mensuel.prix, Decimal("13.00"))  # 0 credit refuse : rien n'est enregistre
        ok = self.client.put(url, json.dumps(corps | {"credits": 50}), content_type="application/json")
        self.assertEqual(ok.status_code, 200, ok.content)
        self.mensuel.refresh_from_db()
        self.assertEqual((self.mensuel.prix, self.mensuel.actif), (Decimal(14), False))
