"""Registre des sources. L'ordre est celui de la collecte.

UNGM : API refusee le 25/08/2026, collecte par la page publique. Ses
conditions d'utilisation demandent un accord ecrit (voir Offre/sources.py).
"""

from .afriquedusud import AfriqueDuSudScraper
from .bonfire import PORTAILS_BONFIRE
from .africacdc import AfricaCdcScraper
from .armp_madagascar import ArmpScraper
from .bad import BadScraper
from .berd import BerdScraper
from .banquemondiale import BanqueMondialeScraper
from .benin import BeninScraper
from .bm_avis import BanqueMondialeAvisScraper
from .boamp import BoampScraper
from .cameroun import CamerounScraper
from .canada import CanadaScraper
from .coi import CoiScraper
from .conservation import ConservationScraper
from .cote_ivoire import CoteIvoireScraper
from .enabel import EnabelScraper
from .fid import FidScraper
from .grants_gov import GrantsGovScraper
from .ghana import GhanaScraper
from .isdb import IsdbScraper
from .jirama import JiramaScraper
from .kenya import KenyaScraper
from .luxdev import LuxdevScraper
from .malawi import MalawiScraper
from .mali import MaliScraper
from .maroc import MarocScraper
from .maurice import MauriceScraper
from .mnp import MnpScraper
from .namibie import NamibieScraper
from .nouvelle_zelande import NouvelleZelandeScraper
from .ouganda import OugandaScraper
from .rwanda import RwandaScraper
from .seychelles import SeychellesScraper
from .ted import TedScraper
from .ue_ft import UeFundingTendersScraper
from .undp import UndpScraper
from .ungm import UngmScraper
from .unjobnet import UnjobnetScraper
from .wwf import WwfScraper
from .bresil import BresilScraper
from .colombie import ColombieScraper
from .flux import (AiibProjetsScraper, AiibScraper, AllemagneScraper, EspagneScraper, RbiScraper,
                   ReliefwebScraper, UruguayScraper)
from .nationaux import (ActScraper, AustralieOccidentaleScraper, CongoScraper, EswatiniScraper,
                        HaitiScraper, LibanScraper, MozambiqueScraper, TerritoireDuNordScraper,
                        VictoriaScraper)
from .ocds import (ContractsFinderScraper, FindATenderScraper, ParaguayScraper, PerouScraper,
                   QuebecScraper)
from .ong import (DrcScraper, GoalScraper, HandicapInternationalScraper, IrcScraper,
                  IslamicReliefScraper, MedairScraper, NrcScraper, PlanInternationalScraper,
                  ScienceForAfricaScraper, WelthungerhilfeScraper)
from .organisations import (BceScraper, OnuAchatsScraper, OpecFundScraper, OsceScraper,
                            PakistanScraper, RavinalaScraper, SeaeScraper, SierraLeoneScraper,
                            SpcScraper, UnionAfricaineScraper, UnitaidScraper)
from .portails import (DelawareScraper, ErateScraper, LosAngelesScraper, MontgomeryScraper,
                       NewYorkScraper, PaysBasScraper, RoumanieScraper, SuisseScraper,
                       TexasDotScraper, TorontoScraper)
from .wordpress import (AcbfScraper, ActionContreLaFaimScraper, AderScraper, AgeturScraper,
                        AgrhymetScraper, AmrefScraper, AsarecaScraper, CeeacScraper, CemacScraper,
                        CicosScraper, ComesaScraper, CoordinationSudScraper, CsiMadagascarScraper,
                        EducationMadagascarScraper, FaraScraper, GretScraper, MeddMadagascarScraper,
                        MiasaScraper, OapiScraper, SanteSudScraper, SolthisScraper,
                        TrademarkAfricaScraper, UetclScraper)

REGISTRE_SCRAPERS = [
    UnjobnetScraper,
    BanqueMondialeScraper,
    BanqueMondialeAvisScraper,
    BadScraper,
    ArmpScraper,
    FidScraper,
    WwfScraper,
    MnpScraper,
    TedScraper,
    BoampScraper,
    CoiScraper,
    MauriceScraper,
    ConservationScraper,
    # Portails nationaux africains, ajoutes le 14/09/2026.
    CamerounScraper,
    MaliScraper,
    GhanaScraper,
    MalawiScraper,
    NamibieScraper,
    AfriqueDuSudScraper,
    MarocScraper,
    BeninScraper,
    KenyaScraper,
    AfricaCdcScraper,
    # Ajoutees le 17/11/2026 apres verification des listes Gemini / Perplexity.
    UndpScraper,
    IsdbScraper,
    JiramaScraper,
    SeychellesScraper,
    UngmScraper,
    # Ajoutees le 19/11/2026 apres recherche web (ecartees : voir Offre/sources.py).
    UeFundingTendersScraper,
    GrantsGovScraper,
    OugandaScraper,
    CoteIvoireScraper,
    # Deuxieme vague du 19/11/2026 : cooperations europeennes, BERD, Rwanda, Canada, Nouvelle-Zelande.
    EnabelScraper,
    LuxdevScraper,
    BerdScraper,
    RwandaScraper,
    CanadaScraper,
    NouvelleZelandeScraper,
    # Troisieme vague du 19/11/2026 : sites WordPress (scrapers/wordpress.py).
    MeddMadagascarScraper,
    CemacScraper,
    GretScraper,
    # Quatrieme vague du 19/11/2026 : 21 sources (Afrique, ONU, Amerique latine, Europe).
    CeeacScraper,
    AgrhymetScraper,
    OapiScraper,
    AmrefScraper,
    UetclScraper,
    AgeturScraper,
    AcbfScraper,
    SanteSudScraper,
    FaraScraper,
    AsarecaScraper,
    OnuAchatsScraper,
    OsceScraper,
    OpecFundScraper,
    ReliefwebScraper,
    UruguayScraper,
    EspagneScraper,
    ContractsFinderScraper,
    PerouScraper,
    ParaguayScraper,
    BresilScraper,
    ColombieScraper,
    # Cinquieme vague du 19/11/2026 : 20 sources (Madagascar, Afrique, ONG, AIIB, Ameriques, Asie).
    MiasaScraper,
    EducationMadagascarScraper,
    AderScraper,
    CsiMadagascarScraper,
    RavinalaScraper,
    ComesaScraper,
    CicosScraper,
    UnionAfricaineScraper,
    SierraLeoneScraper,
    TrademarkAfricaScraper,
    CoordinationSudScraper,
    SolthisScraper,
    ActionContreLaFaimScraper,
    UnitaidScraper,
    AiibScraper,
    AiibProjetsScraper,
    PakistanScraper,
    QuebecScraper,
    SuisseScraper,
    NewYorkScraper,
    # Sixieme vague du 19/11/2026 : 30 sources (ONG, Europe, Australie, Ameriques, Afrique, Inde).
    SeaeScraper,
    BceScraper,
    FindATenderScraper,
    AllemagneScraper,
    PaysBasScraper,
    RoumanieScraper,
    RbiScraper,
    VictoriaScraper,
    ActScraper,
    AustralieOccidentaleScraper,
    TorontoScraper,
    LosAngelesScraper,
    DelawareScraper,
    MontgomeryScraper,
    TexasDotScraper,
    ErateScraper,
    HaitiScraper,
    CongoScraper,
    EswatiniScraper,
    MozambiqueScraper,
    NrcScraper,
    DrcScraper,
    GoalScraper,
    PlanInternationalScraper,
    IslamicReliefScraper,
    WelthungerhilfeScraper,
    HandicapInternationalScraper,
    IrcScraper,
    MedairScraper,
    ScienceForAfricaScraper,
    # Septieme vague (01/12/2026).
    SpcScraper,
    LibanScraper,
    TerritoireDuNordScraper,
    *PORTAILS_BONFIRE,
]
