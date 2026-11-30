"""Titres lisibles : les titres en majuscules des sources passent en casse de phrase."""

from django.test import SimpleTestCase

from apps.offres.requetes import titre_lisible


class Lisibilite(SimpleTestCase):

    def test_titre_en_majuscules_passe_en_casse_de_phrase(self):
        self.assertEqual(titre_lisible("LIVESTOCK FARMING PROMOTION – SUPPLY RFP-2026/014"),
                         "Livestock farming promotion – supply RFP-2026/014")
        self.assertEqual(titre_lisible("Director, Direct Equity Department"),
                         "Director, Direct Equity Department")
        self.assertEqual(titre_lisible("ONU"), "ONU")  # trop court pour juger
