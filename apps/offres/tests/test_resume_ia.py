"""Resume IA d'une offre (Ollama) : genere une fois par langue, en arriere-plan, garde pour tous."""

import json
from datetime import timedelta
from unittest import mock

from django.utils import timezone

from apps.offres.models import Offre, ResumeIA
from apps.offres.services import resume_ia
from apps.offres.tests.test_api_app import Api

URL = "/api/v1/offres/giz-1/resume"


def ollama(*contenus):
    """Reponses successives d'Ollama (/api/chat, sortie JSON)."""
    reponses = []
    for contenu in contenus:
        r = mock.Mock()
        r.json.return_value = {"message": {"content": json.dumps(contenu, ensure_ascii=False)}}
        reponses.append(r)
    return mock.patch("apps.offres.services.resume_ia.requests.post", side_effect=reponses)


def fil_synchrone():
    """Le fil d'arriere-plan s'execute tout de suite (et dans la transaction du test)."""
    return mock.patch("apps.offres.services.resume_ia.threading.Thread",
                      side_effect=lambda target, args, daemon: mock.Mock(start=lambda: target(*args)))


FR = {"resume": "Stage a Berlin pour la GIZ.", "missions": ["Appuyer les conseillers", "[a completer]"],
      "conditions": ["Licence en sciences politiques"], "pratique": ["Berlin", "Date limite : 1er decembre"]}


class ResumeIA_(Api):

    def setUp(self):
        Offre.objects.create(id="giz-1", source="giz", titre="Praktikant*in DIAPOL-CE", organisation="GIZ",
                             pays="Allemagne", description="Ihre Aufgaben ...", lien="https://jobs.giz.de/1")
        self.connecter_appli("lecteur@exemple.org")

    def generer(self, langue="fr"):
        # Fil synchrone a l'exterieur : les rappels « apres commit » partent a la sortie de la capture.
        with fil_synchrone(), self.captureOnCommitCallbacks(execute=True):
            return self.appel("post", f"{URL}/{langue}/generer/")

    def test_genere_une_fois_puis_sert_le_cache(self):
        self.assertEqual(self.appel("get", f"{URL}/fr/").json(), {"statut": "absent", "contenu": None})
        with ollama(FR) as appel:
            self.assertEqual(self.generer().status_code, 202)
        demande = appel.call_args.kwargs["json"]
        self.assertEqual(demande["format"], resume_ia.SCHEMA)
        self.assertIn("français", demande["messages"][1]["content"])
        lu = self.appel("get", f"{URL}/fr/").json()
        self.assertEqual(lu["statut"], "pret")
        self.assertEqual(lu["contenu"]["missions"], ["Appuyer les conseillers"])  # gabarit [..] retire
        # Deuxieme demande, autre compte : rien de regenere.
        self.connecter_appli("autre@exemple.org")
        with ollama() as appel:
            self.assertEqual(self.generer().status_code, 200)
        appel.assert_not_called()

    def test_ecriture_ratee_rattrapee_par_une_traduction(self):
        ja = {"resume": "ベルリンでのインターンシップ。", "missions": ["アドバイザーを支援する"],
              "conditions": ["学士号"], "pratique": ["ベルリン"]}
        with ollama({**FR, "resume": "Internship in Berlin."}, ja) as appel:
            self.generer("ja")
        self.assertEqual(appel.call_count, 2)
        self.assertEqual(ResumeIA.objects.get(langue="ja").contenu["resume"], "ベルリンでのインターンシップ。")

    def test_echec_puis_nouvel_essai(self):
        with mock.patch("apps.offres.services.resume_ia.requests.post", side_effect=OSError("Ollama arrete")):
            self.generer()
        self.assertEqual(self.appel("get", f"{URL}/fr/").json()["statut"], "echec")
        with ollama(FR):
            self.generer()
        self.assertEqual(ResumeIA.objects.get().statut, ResumeIA.PRET)

    def test_generation_perdue_relancee_et_langue_inconnue(self):
        perdu = ResumeIA.objects.create(offre_id="giz-1", langue="fr")
        ResumeIA.objects.filter(pk=perdu.pk).update(maj_le=timezone.now() - timedelta(minutes=10))
        with ollama(FR):
            self.generer()
        self.assertEqual(ResumeIA.objects.get().statut, ResumeIA.PRET)
        self.assertEqual(self.appel("post", f"{URL}/xx/generer/").status_code, 400)
        self.assertEqual(self.appel("post", "/api/v1/offres/inconnue/resume/fr/generer/").status_code, 404)
