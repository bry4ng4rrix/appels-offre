"""Comptes : inscription, connexion, Google, roles ADMIN / USER.

Aucun appel reseau : l'echange de code et le decodage du jeton Google sont simules.
"""

import os
import re
from unittest import mock
from urllib.parse import parse_qs, urlparse

from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount
from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from allauth.socialaccount.providers.oauth2.client import OAuth2Client
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from apps.offres.models import Offre
from apps.offres.tests.outils import connecter, poster_json

User = get_user_model()
MDP = "Un-mot-de-passe-solide-42"
APP = "/_allauth/app/v1"
GOOGLE = {"google": {"APPS": [{"client_id": "id-de-test", "secret": "secret-de-test"}],
                     "SCOPE": ["openid", "profile", "email"]}}


def lien(message) -> str:
    return re.search(r"https?://\S+", message.body).group(0)


def compte_verifie(email, **champs):
    user = User.objects.create_user(email.split("@")[0], email=email, password=MDP, **champs)
    EmailAddress.objects.create(user=user, email=email, verified=True, primary=True)
    return user


class Inscription(TestCase):
    """Inscription par l'API des frontends (allauth headless) : Django ne sert plus de formulaire."""

    def test_inscription_puis_confirmation_par_le_frontend(self):
        """Verification obligatoire : pas de connexion avant le lien de l'email, qui mene au frontend."""
        reponse = poster_json(self.client, f"{APP}/auth/signup", {"email": "direct@exemple.org", "password": MDP})
        self.assertEqual(reponse.status_code, 401, reponse.content)
        self.assertTrue(any(f["id"] == "verify_email" and f.get("is_pending") for f in reponse.json()["data"]["flows"]))
        self.assertFalse(User.objects.get(email="direct@exemple.org").is_staff)
        connexion = {"email": "direct@exemple.org", "password": MDP}
        self.assertEqual(poster_json(self.client, f"{APP}/auth/login", connexion).status_code, 401)
        self.assertEqual(mail.outbox[0].subject, "[Label Collectes] Confirmez votre adresse email")
        self.assertIn("Nous vous remercions de votre inscription", mail.outbox[0].body)
        adresse = lien(mail.outbox[0])
        self.assertTrue(adresse.startswith(f"{settings.FRONTEND_URL}/verifier-email?cle="), adresse)
        cle = parse_qs(urlparse(adresse).query)["cle"][0]
        self.assertIn(poster_json(self.client, f"{APP}/auth/email/verify", {"key": cle}).status_code, (200, 401))
        self.assertTrue(EmailAddress.objects.get(email="direct@exemple.org").verified)
        jeton = poster_json(self.client, f"{APP}/auth/login", connexion).json()["meta"]["session_token"]
        self.assertEqual(self.client.get("/api/v1/moi/", HTTP_X_SESSION_TOKEN=jeton).status_code, 200)

    def test_l_inscription_ne_donne_jamais_le_role_admin(self):
        poster_json(self.client, f"{APP}/auth/signup", {
            "email": "malin@exemple.org", "password": MDP, "is_staff": True, "is_superuser": True})
        user = User.objects.get(email="malin@exemple.org")
        self.assertFalse(user.is_staff or user.is_superuser)

    def test_les_emails_partent_par_le_serveur_configure(self):
        compte_verifie("x@exemple.org")
        faux = mock.Mock()
        with mock.patch("apps.offres.services.notification.NotificationService.configuration",
                        return_value=(faux, "veille@exemple.org", [])):
            poster_json(self.client, f"{APP}/auth/password/request", {"email": "x@exemple.org"})
        (message,), = faux.send_messages.call_args.args
        self.assertEqual((message.to, message.from_email), (["x@exemple.org"], "veille@exemple.org"))


class Connexion(TestCase):

    def setUp(self):
        compte_verifie("membre@exemple.org")

    def connexion(self, mot_de_passe):
        return poster_json(self.client, f"{APP}/auth/login", {"email": "membre@exemple.org", "password": mot_de_passe})

    def test_mauvais_mot_de_passe(self):
        reponse = self.connexion("faux")
        self.assertEqual(reponse.status_code, 400)
        self.assertNotIn("session_token", reponse.json().get("meta", {}))

    def test_trop_d_echecs_bloquent_le_compte_un_moment(self):
        for _ in range(5):
            self.connexion("faux")
        self.assertNotEqual(self.connexion(MDP).status_code, 200)

    def test_reinitialisation_du_mot_de_passe_par_le_frontend(self):
        poster_json(self.client, f"{APP}/auth/password/request", {"email": "membre@exemple.org"})
        self.assertEqual(len(mail.outbox), 1)
        # Le lien de l'email mene a la page du frontend, qui renvoie la cle a l'API.
        self.assertEqual(mail.outbox[0].subject, "[Label Collectes] Réinitialisation de votre mot de passe")
        adresse = lien(mail.outbox[0])
        self.assertTrue(adresse.startswith(f"{settings.FRONTEND_URL}/mot-de-passe-oublie/nouveau?cle="), adresse)
        cle = parse_qs(urlparse(adresse).query)["cle"][0]
        nouveau = "Encore-plus-solide-2026"
        reponse = poster_json(self.client, f"{APP}/auth/password/reset", {"key": cle, "password": nouveau})
        self.assertIn(reponse.status_code, (200, 401), reponse.content)  # 401 : change, connexion a faire
        self.assertTrue(User.objects.get(email="membre@exemple.org").check_password(nouveau))


@override_settings(SOCIALACCOUNT_PROVIDERS=GOOGLE)
class ConnexionGoogle(TestCase):

    def connexion_google(self, **revendications):
        donnees = {"sub": "1234567890", "email": "jean@gmail.com", "email_verified": True,
                   "given_name": "Jean", "family_name": "Rakoto",
                   "picture": "https://lh3.googleusercontent.com/photo"} | revendications
        depart = self.client.post("/_allauth/browser/v1/auth/provider/redirect",
                                  {"provider": "google", "callback_url": "/", "process": "login"})
        cible = urlparse(depart["Location"])
        self.assertEqual(cible.netloc, "accounts.google.com")
        parametres = parse_qs(cible.query)
        self.assertEqual(parametres["client_id"], ["id-de-test"])
        self.assertTrue(parametres["redirect_uri"][0].endswith("/comptes/google/login/callback/"))
        with mock.patch.object(OAuth2Client, "get_access_token",
                               return_value={"access_token": "a", "id_token": "j", "expires_in": 3600}), \
             mock.patch.object(GoogleOAuth2Adapter, "_decode_id_token", return_value=donnees):
            return self.client.get("/comptes/google/login/callback/",
                                   {"code": "c", "state": parametres["state"][0]})

    def test_premiere_connexion_cree_un_compte_user(self):
        self.connexion_google()
        user = User.objects.get(email="jean@gmail.com")
        self.assertEqual((user.first_name, user.last_name, user.is_staff), ("Jean", "Rakoto", False))
        self.assertTrue(EmailAddress.objects.get(user=user).verified)
        self.assertEqual(SocialAccount.objects.get(user=user).extra_data["picture"],
                         "https://lh3.googleusercontent.com/photo")
        self.assertEqual(self.client.get("/api/v1/moi/").status_code, 200)

    def test_un_compte_existant_au_meme_email_verifie_est_relie(self):
        existant = compte_verifie("jean@gmail.com")
        self.connexion_google()
        self.assertEqual(User.objects.filter(email="jean@gmail.com").count(), 1)
        self.assertEqual(SocialAccount.objects.get(provider="google").user, existant)

    def connexion_jeton(self, appareil="", **revendications):
        """Bouton « Se connecter avec Google » du frontend : Next transmet le jeton d'identite."""
        donnees = {"sub": "987", "email": "awa@gmail.com", "email_verified": True,
                   "given_name": "Awa", "family_name": "Diallo"} | revendications
        with mock.patch("allauth.socialaccount.providers.google.views._verify_and_decode", return_value=donnees):
            return poster_json(self.client, f"{APP}/auth/provider/token",
                               {"provider": "google", "process": "login",
                                "token": {"client_id": "id-de-test", "id_token": "jwt"}},
                               HTTP_X_APPAREIL=appareil)

    def test_jeton_google_cree_le_compte_et_ouvre_une_session(self):
        reponse = self.connexion_jeton(appareil="tel-1")
        self.assertEqual(reponse.status_code, 200, reponse.content)
        jeton = reponse.json()["meta"]["session_token"]
        self.assertEqual(self.client.get("/api/v1/moi/", HTTP_X_SESSION_TOKEN=jeton).json()["prenom"], "Awa")
        self.assertTrue(EmailAddress.objects.get(email="awa@gmail.com").verified)

    def test_jeton_google_un_seul_compte_par_appareil(self):
        self.connexion_jeton(appareil="tel-1")
        self.assertEqual(self.connexion_jeton(appareil="tel-1", sub="988", email="autre@gmail.com").status_code, 403)
        self.assertFalse(User.objects.filter(email="autre@gmail.com").exists())
        # Revenir sur son propre compte depuis cet appareil reste permis.
        self.assertEqual(self.connexion_jeton(appareil="tel-1").status_code, 200)

    def test_un_email_non_verifie_par_google_ne_relie_rien(self):
        existant = compte_verifie("jean@gmail.com")
        self.connexion_google(email_verified=False)
        self.assertFalse(SocialAccount.objects.filter(user=existant).exists())
        self.assertNotEqual(self.client.session.get("_auth_user_id"), str(existant.pk))


class Roles(TestCase):
    """Le serveur refuse : masquer un bouton dans le frontend ne suffit pas."""

    ADMIN_GET = ["/api/v1/admin/taches/", "/api/v1/admin/parametres/", "/api/v1/admin/abonnements/"]
    ADMIN_POST = ["/api/v1/admin/taches/lancer/veille/", "/api/v1/admin/offres/o-1/echeance/",
                  "/api/v1/admin/offres/o-1/decision/", "/api/v1/admin/parametres/email/",
                  "/api/v1/admin/parametres/email/tester/", "/api/v1/admin/cles/",
                  "/api/v1/admin/secteurs/", "/api/v1/admin/pays/", "/api/v1/admin/taches/toutes/suspendre/"]

    def setUp(self):
        Offre.objects.create(id="o-1", source="test", titre="Offre", pertinent=True)

    def test_un_user_n_accede_a_aucune_fonction_admin(self):
        connecter(self.client, admin=False)
        for url in self.ADMIN_GET:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
        for url in self.ADMIN_POST:
            with self.subTest(url=url):
                reponse = poster_json(self.client, url, {"statut": "gagne", "nom": "x", "echeance": "2030-01-01"})
                self.assertEqual(reponse.status_code, 403)
        self.assertFalse(Offre.objects.get(pk="o-1").date_limite)

    def test_un_user_consulte_les_offres(self):
        connecter(self.client, admin=False)
        for url in ("/api/v1/offres/", "/api/v1/offres/o-1/", "/api/v1/carte/points/"):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_un_admin_accede_a_tout(self):
        connecter(self.client)
        for url in self.ADMIN_GET + ["/api/v1/offres/"]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_un_admin_desactive_perd_l_acces(self):
        admin = connecter(self.client)
        admin.is_active = False
        admin.save()
        self.assertIn(self.client.get("/api/v1/admin/parametres/").status_code, (401, 403))


class CreerAdmin(TestCase):

    def test_creer_puis_se_connecter_sans_lien_de_verification(self):
        with mock.patch.dict(os.environ, {"CREER_ADMIN_MOT_DE_PASSE": MDP}):
            call_command("creer_admin", "--email", "Chef@Exemple.org", stdout=mock.Mock())
        admin = User.objects.get(email="chef@exemple.org")
        self.assertTrue(admin.is_staff and admin.is_superuser)
        jeton = poster_json(self.client, f"{APP}/auth/login",
                            {"email": "chef@exemple.org", "password": MDP}).json()["meta"]["session_token"]
        self.assertEqual(self.client.get("/api/v1/admin/parametres/", HTTP_X_SESSION_TOKEN=jeton).status_code, 200)

    def test_promouvoir_un_compte_existant(self):
        compte_verifie("membre@exemple.org")
        with mock.patch.dict(os.environ, {"CREER_ADMIN_MOT_DE_PASSE": MDP}):
            call_command("creer_admin", "--email", "membre@exemple.org", stdout=mock.Mock())
        self.assertEqual(User.objects.filter(email="membre@exemple.org").count(), 1)
        self.assertTrue(User.objects.get(email="membre@exemple.org").is_staff)

    def test_mot_de_passe_faible_refuse(self):
        with mock.patch.dict(os.environ, {"CREER_ADMIN_MOT_DE_PASSE": "1234"}), \
             self.assertRaises(CommandError):
            call_command("creer_admin", "--email", "chef@exemple.org")
        self.assertFalse(User.objects.filter(email="chef@exemple.org").exists())
