"""Portails d'achat Bonfire (Euna) : villes, comtes et universites d'Amerique du Nord.

Chaque portail publie la liste de ses appels ouverts en JSON, sans compte : numero,
titre, date de cloture (UTC). Une source = un portail, declare en trois attributs
(voir les classes en fin de module). La fiche d'un appel refuse les robots (403) mais
s'ouvre dans un navigateur.
"""

import time
from datetime import date

from .base import BaseScraper
from .http import get_json
from Offre.sources import BONFIRE_FICHE, BONFIRE_LISTE, BONFIRE_PORTAIL, FIRST_RUN_MAX_ITEMS

HEADERS = {"User-Agent": "veille-appels/1.0", "Accept": "application/json"}


class BonfireScraper(BaseScraper):
    #: Domaine du portail, ex. "victoria.bonfirehub.ca".
    portail: str = ""
    organisation: str = ""
    pays: str = ""
    #: Meme hebergeur : les portails sont interroges l'un apres l'autre...
    groupe = "bonfire"
    #: ...et espaces : Bonfire repond 429 a des appels enchaines depuis la meme adresse.
    pause: float = 4

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if cls.portail:
            cls.site = BONFIRE_PORTAIL.format(portail=cls.portail)

    def normalize(self, projet: dict) -> dict | None:
        titre = (projet.get("ProjectName") or "").strip()
        ident = projet.get("ProjectID")
        if not titre or not ident:
            return None
        reference = (projet.get("ReferenceID") or "").strip()
        return {
            "id": f"bonfire-{self.portail.split('.')[0]}-{ident}",
            "source": self.source_key,
            "titre": titre,
            "organisation": self.organisation,
            "pays": self.pays,
            "date_publication": "",
            "date_limite": (projet.get("DateClose") or "")[:10],
            "description": f"Appel {reference} de {self.organisation}. {titre}" if reference
                           else f"Appel de {self.organisation}. {titre}",
            "lien": BONFIRE_FICHE.format(portail=self.portail, id=ident),
        }

    def scrape(self, seen_ids, complet=False):
        limite = None if complet or seen_ids else FIRST_RUN_MAX_ITEMS
        time.sleep(self.pause)
        projets = ((get_json(BONFIRE_LISTE.format(portail=self.portail), HEADERS) or {})
                   .get("payload") or {}).get("projects") or {}
        aujourdhui = date.today().isoformat()
        items = [i for i in map(self.normalize, projets.values())
                 if i and i["id"] not in seen_ids and (not i["date_limite"] or i["date_limite"] >= aujourdhui)]
        return items[:limite] if limite else items


# --- Etats-Unis ---

class PennbidScraper(BonfireScraper):
    source_key, nom = "bonfire_pennbid", "PennBid (achats publics, Pennsylvanie)"
    portail, organisation, pays = "pennbid.bonfirehub.com", "PennBid (communes de Pennsylvanie)", "Etats-Unis"


class CharlotteScraper(BonfireScraper):
    source_key, nom = "bonfire_charlotte", "Charlotte (Caroline du Nord)"
    portail, organisation, pays = "charlottenc.bonfirehub.com", "City of Charlotte", "Etats-Unis"


class FortWorthScraper(BonfireScraper):
    source_key, nom = "bonfire_fort_worth", "Fort Worth (Texas)"
    portail, organisation, pays = "fortworthtexas.bonfirehub.com", "City of Fort Worth", "Etats-Unis"


class LouisvilleScraper(BonfireScraper):
    source_key, nom = "bonfire_louisville", "Louisville (Kentucky)"
    portail, organisation, pays = "louisvilleky.bonfirehub.com", "Louisville Metro Government", "Etats-Unis"


class SiouxFallsScraper(BonfireScraper):
    source_key, nom = "bonfire_sioux_falls", "Sioux Falls (Dakota du Sud)"
    portail, organisation, pays = "siouxfalls.bonfirehub.com", "City of Sioux Falls", "Etats-Unis"


class AlleghenyScraper(BonfireScraper):
    source_key, nom = "bonfire_allegheny", "Comte d'Allegheny (Pennsylvanie)"
    portail, organisation, pays = "alleghenycounty.bonfirehub.com", "Allegheny County", "Etats-Unis"


class ArlingtonScraper(BonfireScraper):
    source_key, nom = "bonfire_arlington", "Arlington (Texas)"
    portail, organisation, pays = "arlingtontx.bonfirehub.com", "City of Arlington", "Etats-Unis"


class KansasCityScraper(BonfireScraper):
    source_key, nom = "bonfire_kansas_city", "Kansas City (Missouri)"
    portail, organisation, pays = "kcmo.bonfirehub.com", "City of Kansas City, Missouri", "Etats-Unis"


class BoulderScraper(BonfireScraper):
    source_key, nom = "bonfire_boulder", "Comte de Boulder (Colorado)"
    portail, organisation, pays = "bouldercounty.bonfirehub.com", "Boulder County", "Etats-Unis"


# --- Canada ---

class VictoriaBcScraper(BonfireScraper):
    source_key, nom = "bonfire_victoria", "Victoria (Colombie-Britannique)"
    portail, organisation, pays = "victoria.bonfirehub.ca", "City of Victoria", "Canada"


class KelownaScraper(BonfireScraper):
    source_key, nom = "bonfire_kelowna", "Kelowna (Colombie-Britannique)"
    portail, organisation, pays = "kelowna.bonfirehub.ca", "City of Kelowna", "Canada"


class MississaugaScraper(BonfireScraper):
    source_key, nom = "bonfire_mississauga", "Mississauga (Ontario)"
    portail, organisation, pays = "mississauga.bonfirehub.ca", "City of Mississauga", "Canada"


class UTorontoScraper(BonfireScraper):
    source_key, nom = "bonfire_utoronto", "Universite de Toronto"
    portail, organisation, pays = "utoronto.bonfirehub.ca", "University of Toronto", "Canada"


class UbcScraper(BonfireScraper):
    source_key, nom = "bonfire_ubc", "Universite de la Colombie-Britannique (UBC)"
    portail, organisation, pays = "ubc.bonfirehub.ca", "University of British Columbia", "Canada"


class UAlbertaScraper(BonfireScraper):
    source_key, nom = "bonfire_ualberta", "Universite de l'Alberta"
    portail, organisation, pays = "ualberta.bonfirehub.ca", "University of Alberta", "Canada"


class CarletonScraper(BonfireScraper):
    source_key, nom = "bonfire_carleton", "Universite Carleton (Ottawa)"
    portail, organisation, pays = "carleton.bonfirehub.ca", "Carleton University", "Canada"


class UWaterlooScraper(BonfireScraper):
    source_key, nom = "bonfire_uwaterloo", "Universite de Waterloo"
    portail, organisation, pays = "uwaterloo.bonfirehub.ca", "University of Waterloo", "Canada"


PORTAILS_BONFIRE = [PennbidScraper, CharlotteScraper, FortWorthScraper, LouisvilleScraper, SiouxFallsScraper,
                    AlleghenyScraper, ArlingtonScraper, KansasCityScraper, BoulderScraper, VictoriaBcScraper,
                    KelownaScraper, MississaugaScraper, UTorontoScraper, UbcScraper, UAlbertaScraper,
                    CarletonScraper, UWaterlooScraper]
