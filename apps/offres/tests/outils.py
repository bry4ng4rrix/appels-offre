"""Adaptateur : les anciens tests de scrapers sont des fonctions test_*.

en_cas_de_test(globals()) en fait un SimpleTestCase que le lanceur Django
decouvre, sans reecrire chaque assertion.
"""

from django.test import SimpleTestCase, TestCase


def en_cas_de_test(espace: dict, nom: str = "Essais"):
    attributs = {"__module__": espace["__name__"]}
    attributs.update({cle: staticmethod(f) for cle, f in espace.items()
                      if cle.startswith("test_") and callable(f)})
    return type(nom, (SimpleTestCase,), attributs)


def connecter(client, admin: bool = True):
    """Ouvre une session : ADMIN (is_staff) par defaut, USER sinon."""
    from django.contrib.auth import get_user_model
    nom = "admin-test" if admin else "membre-test"
    user = get_user_model().objects.create_user(
        nom, email=f"{nom}@exemple.org", password="mdp-de-test-1234", is_staff=admin)
    client.force_login(user)
    return user


class AvecAdmin(TestCase):
    """Les vues d'administration (taches, parametres) exigent un admin connecte."""

    def setUp(self):
        super().setUp()
        self.admin = connecter(self.client)


def ids_filtres(**params) -> set:
    """Les offres que retient la selection de la liste (requetes.filtrer, celle de l'API),
    dans l'ordre et la taille de sa premiere page."""
    from django.test import RequestFactory

    from apps.offres.requetes import PAR_PAGE, filtrer
    lot, _ = filtrer(RequestFactory().get("/", params))
    return set(lot.order_by("date_limite", "-date_ajout").values_list("id", flat=True)[:PAR_PAGE])


def poster_json(client, url, corps, **entetes):
    """POST JSON avec la session du client de test (SessionAuthentication de l'API)."""
    import json
    return client.post(url, json.dumps(corps), content_type="application/json", **entetes)
