"""Paiement en ligne Papi.mg : lien, notification signee, releve du statut, rattrapage."""

import hashlib
import hmac
import json
import time
from decimal import Decimal
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import override_settings

from apps.offres.models import Abonnement, Paiement, Plan
from apps.offres.services import papi
from apps.offres.tests.test_api_app import Api

SECRET = "pwhsec_" + "ab" * 32
URL_NOTIF = "/api/v1/paiements/papi/notification/"


def signer(corps: bytes, t=None, secret=SECRET) -> str:
    t = int(time.time()) if t is None else t
    return f"t={t},v1={hmac.new(secret.encode(), f'{t}.'.encode() + corps, hashlib.sha256).hexdigest()}"


def reponse_papi(code=200, data=None):
    r = mock.Mock(status_code=code)
    r.json.return_value = {"data": data} if code < 400 else {"error": {"code": "X", "message": "non"}}
    return r


LIEN = {"paymentLink": "https://payment-form.papi.mg/boutique/payments/jwt", "notificationToken": "jeton-123"}


@override_settings(PAPI_TOKEN="cle-test", PAPI_SECRET=SECRET, ARIARY_PAR_DOLLAR=4500,
                   FRONTEND_URL="https://app.exemple.org", PAPI_NOTIFICATION_URL="https://api.exemple.org/n/")
class Paiements(Api):

    def setUp(self):
        self.plan = Plan.objects.create(nom="Mensuel", prix=Decimal("13"), credits=50, par_jour=True,
                                        duree_jours=30)
        self.connecter_appli("client@exemple.org")
        self.user = get_user_model().objects.get(email="client@exemple.org")

    def payer(self):
        with mock.patch("requests.request", return_value=reponse_papi(data=LIEN)) as appel:
            r = self.appel("post", "/api/v1/paiements/", {"plan": self.plan.pk})
        return r, appel

    def notifier(self, paiement, entete=None, **champs):
        corps = json.dumps({"paymentStatus": "SUCCESS", "paymentMethod": "MVOLA", "amount": paiement.montant,
                            "fee": 2470, "merchantPaymentReference": paiement.reference,
                            "paymentReference": "uuid-papi", "notificationToken": paiement.jeton,
                            **champs}).encode()
        return self.client.post(URL_NOTIF, corps, content_type="application/json",
                                HTTP_X_PAPI_SIGNATURE=entete or signer(corps))

    def test_signature_du_vecteur_de_la_doc(self):
        corps = b'{"paymentReference":"PAPI-TEST-0001","paymentStatus":"SUCCESS","amount":150000}'
        entete = "t=1757750400,v1=66c446f11f07c733a8ded2580681d7e0430cc490637479178506fd2a66595d53"
        secret = "pwhsec_5f1c2b7e9a0d4c3b8e6f1a2d9c7b4e0f3a6d8c1b5e9f2a7d4c0b3e6f9a1d8c2b"
        with override_settings(PAPI_SECRET=secret):
            self.assertTrue(papi.signature_valide(entete, corps, maintenant=1757750400))
            self.assertFalse(papi.signature_valide(entete, corps + b" ", maintenant=1757750400))
            self.assertFalse(papi.signature_valide(entete, corps, maintenant=1757750400 + 301))  # rejeu

    def test_lien_en_ariary_puis_repris(self):
        self.assertEqual(self.plan.prix_ariary, 58500)
        annuel = Plan.objects.create(nom="Annuel test", prix=Decimal("99"), credits=100,
                                     par_jour=True, duree_jours=365)
        self.assertEqual(annuel.prix_ariary, 445500)
        r, appel = self.payer()
        self.assertEqual(r.status_code, 201, r.content)
        corps = appel.call_args.kwargs["json"]
        self.assertEqual((corps["amount"], corps["validDuration"]), (58500, 24))
        self.assertEqual(corps["notificationUrl"], "https://api.exemple.org/n/")
        self.assertTrue(corps["successUrl"].startswith("https://app.exemple.org/abonnement/paiement?ref=LC"))
        self.assertEqual(appel.call_args.kwargs["headers"], {"Token": "cle-test"})
        self.assertEqual(r.json()["lien"], LIEN["paymentLink"])
        # Deuxieme clic : le lien encore ouvert chez Papi est repris, sans en creer un autre.
        ouvert = reponse_papi(data={"linkStatus": "ACTIVE", "paymentStatus": None})
        with mock.patch("requests.request", return_value=ouvert) as appel2:
            r2 = self.appel("post", "/api/v1/paiements/", {"plan": self.plan.pk})
        self.assertEqual(r2.json()["reference"], r.json()["reference"])
        self.assertEqual(appel2.call_args.args[0], "GET")
        self.assertFalse(Abonnement.objects.exists())  # rien a valider pour l'admin

    def test_lien_deja_paye_jamais_repris(self):
        """Notification perdue : le lien paye n'est pas re-propose (double paiement)."""
        self.payer()
        premier = Paiement.objects.get()
        paye = reponse_papi(data={"linkStatus": "PAID", "paymentStatus": "SUCCESS", "amount": 58500})
        with mock.patch("requests.request", side_effect=[paye, reponse_papi(data={**LIEN, "paymentLink": "https://p/2"})]):
            r = self.appel("post", "/api/v1/paiements/", {"plan": self.plan.pk})
        self.assertNotEqual(r.json()["reference"], premier.reference)
        premier.refresh_from_db()
        self.assertEqual(premier.statut, Paiement.PAYE)
        self.assertEqual(Abonnement.objects.count(), 1)

    def test_notification_valide_l_abonnement_une_seule_fois(self):
        self.payer()
        p = Paiement.objects.get()
        self.assertEqual(self.notifier(p).status_code, 200)
        self.assertEqual(self.notifier(p).status_code, 200)  # renvoi depuis le tableau de bord
        p.refresh_from_db()
        self.assertEqual((p.statut, p.methode, p.frais, p.papi_reference), (Paiement.PAYE, "MVOLA", 2470, "uuid-papi"))
        a = Abonnement.objects.get()
        self.assertEqual((a.statut, a.credits_jour, a.valide_par, a.user), (Abonnement.VALIDE, 50, None, self.user))
        self.assertEqual(p.abonnement, a)
        credits = self.appel("get", "/api/v1/abonnements/").json()["credits"]
        self.assertEqual(credits["du_jour"], 50)

    def test_notification_refusee(self):
        self.payer()
        p = Paiement.objects.get()
        corps = b'{"paymentStatus":"SUCCESS"}'
        self.assertEqual(self.client.post(URL_NOTIF, corps, content_type="application/json").status_code, 401)
        self.assertEqual(self.notifier(p, entete=signer(b"autre chose")).status_code, 401)
        self.assertEqual(self.notifier(p, entete="t=1,v1=00").status_code, 401)
        self.assertEqual(self.notifier(p, notificationToken="faux").status_code, 403)
        self.assertEqual(self.notifier(p, merchantPaymentReference="LC0-inconnu").status_code, 404)
        self.assertEqual(self.notifier(p, amount=300).status_code, 200)  # montant trop bas
        p.refresh_from_db()
        self.assertEqual(p.statut, Paiement.ECHEC)
        self.assertFalse(Abonnement.objects.exists())

    def test_statut_releve_au_retour_et_par_le_planificateur(self):
        self.payer()
        p = Paiement.objects.get()
        actif = reponse_papi(data={"linkStatus": "ACTIVE", "paymentStatus": "FAILED", "message": "Solde insuffisant"})
        with mock.patch("requests.request", return_value=actif):
            r = self.appel("get", f"/api/v1/paiements/{p.reference}/").json()
        self.assertEqual((r["statut"], r["detail"]), ("attente", "Solde insuffisant"))
        paye = reponse_papi(data={"linkStatus": "PAID", "paymentStatus": "SUCCESS", "amount": 58500.0,
                                  "paymentMethod": "ORANGE_MONEY", "papiPaymentReference": "uuid-2"})
        with mock.patch("requests.request", return_value=paye):
            self.assertEqual(papi.verifier_en_attente(), 1)
        p.refresh_from_db()
        self.assertEqual((p.statut, p.methode), (Paiement.PAYE, "ORANGE_MONEY"))
        self.assertEqual(Abonnement.objects.get().statut, Abonnement.VALIDE)
        # Le paiement d'un autre compte reste invisible.
        self.connecter_appli("autre@exemple.org")
        self.assertEqual(self.appel("get", f"/api/v1/paiements/{p.reference}/").status_code, 404)

    def test_lien_expire_et_papi_injoignable(self):
        self.payer()
        p = Paiement.objects.get()
        with mock.patch("requests.request", return_value=reponse_papi(data={"linkStatus": "EXPIRED"})):
            papi.verifier(p)
        p.refresh_from_db()
        self.assertEqual(p.statut, Paiement.EXPIRE)
        # Nouveau lien, mais Papi refuse : erreur lisible, rien en base.
        with mock.patch("requests.request", return_value=reponse_papi(400)):
            r = self.appel("post", "/api/v1/paiements/", {"plan": self.plan.pk})
        self.assertEqual(r.status_code, 502)
        self.assertIn("refusé", r.json()["erreur"])
        self.assertEqual(Paiement.objects.count(), 1)

    def test_sans_cle_pas_de_paiement_en_ligne(self):
        with override_settings(PAPI_TOKEN=""):
            self.assertFalse(self.appel("get", "/api/v1/reference/").json()["paiement_en_ligne"])
            self.assertEqual(self.appel("post", "/api/v1/paiements/", {"plan": self.plan.pk}).status_code, 502)
        self.assertTrue(self.appel("get", "/api/v1/reference/").json()["paiement_en_ligne"])
        plans = {p["id"]: p for p in self.appel("get", "/api/v1/plans/").json()}
        self.assertEqual(plans[self.plan.pk]["prix_ariary"], 58500)
