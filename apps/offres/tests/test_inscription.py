"""Inscription par l'API headless : emails d'essai, un compte par appareil, IP deja vue sans essai.
Compte cree = 401 « adresse a confirmer » (verification obligatoire) ; refus = 400."""

import json

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.offres.models import Inscription, Parametres, Preferences
from apps.offres.services.alertes import gratuits_restants


def essai(email):
    """Emails d'essai qui restent au compte (3 offerts par defaut)."""
    user = get_user_model().objects.get(email=email)
    return gratuits_restants(user, Preferences.de(user), Parametres.charger().emails_gratuits)


class Inscriptions(TestCase):

    def inscrire(self, email, ip="41.1.1.1", appareil="appareil-a", **extra):
        # Le frontend Next appelle depuis le reseau interne (127.0.0.1 ici) et passe l'origine du visiteur.
        return self.client.post("/_allauth/app/v1/auth/signup",
                                json.dumps({"email": email, "password": "mdp-de-test-1234"}),
                                content_type="application/json",
                                HTTP_X_CLIENT_IP=ip, HTTP_X_APPAREIL=appareil, **extra)

    def test_nouveau_compte_emails_d_essai_et_empreintes_pas_en_clair(self):
        self.assertEqual(self.inscrire("a@exemple.org").status_code, 401)
        i = Inscription.objects.get(user__email="a@exemple.org")
        self.assertEqual(essai("a@exemple.org"), 3)
        self.assertEqual(len(i.ip), 64)
        self.assertNotIn("41.1.1.1", i.ip)

    def test_meme_appareil_refuse(self):
        self.inscrire("a@exemple.org")
        refus = self.inscrire("b@exemple.org", ip="41.2.2.2")
        self.assertEqual(refus.status_code, 400, refus.content)
        self.assertEqual(refus.json()["errors"][0]["code"], "appareil_deja_utilise")
        self.assertFalse(get_user_model().objects.filter(email="b@exemple.org").exists())

    def test_meme_ip_compte_cree_sans_essai(self):
        self.inscrire("a@exemple.org")
        self.assertEqual(self.inscrire("b@exemple.org", appareil="appareil-b").status_code, 401)
        self.assertEqual(essai("b@exemple.org"), 0)
        self.assertEqual(essai("a@exemple.org"), 3)  # le premier compte de l'IP garde le sien

    def test_en_tetes_ignores_depuis_internet(self):
        # Appel direct depuis une adresse publique : X-Appareil et X-Client-Ip ne sont pas crus.
        self.inscrire("a@exemple.org", REMOTE_ADDR="8.8.8.8")
        reponse = self.inscrire("b@exemple.org", ip="41.9.9.9", REMOTE_ADDR="8.8.4.4")
        self.assertEqual(reponse.status_code, 401, reponse.content)
        b = Inscription.objects.get(user__email="b@exemple.org")
        self.assertEqual(b.appareil, "")
        self.assertEqual(essai("b@exemple.org"), 3)  # IP reelle 8.8.4.4 : nouvelle
