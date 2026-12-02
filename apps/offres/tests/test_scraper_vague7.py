"""Septieme vague du 01/12/2026 : 20 sources (Bonfire, Communaute du Pacifique, Liban,
Territoire du Nord). Sans reseau : extraits reels des pages et des listes JSON."""

from datetime import date, timedelta
from unittest.mock import patch

from apps.offres.scrapers import bonfire, nationaux, organisations
from apps.offres.tests.outils import en_cas_de_test

DEMAIN = (date.today() + timedelta(days=1)).isoformat()
HIER = (date.today() - timedelta(days=1)).isoformat()


def test_bonfire_appels_ouverts_seulement():
    liste = {"success": 1, "payload": {"departments": [], "projects": {
        "250718": {"ProjectID": "250718", "ReferenceID": "269- 2027-2015", "ProjectName": "Old Concord Road ITB",
                   "DateClose": f"{DEMAIN} 19:00:00", "DepartmentID": "4895"},
        "250001": {"ProjectID": "250001", "ReferenceID": "", "ProjectName": "Deja clos", "DateClose": f"{HIER} 19:00:00"},
        "250002": {"ProjectID": "250002", "ProjectName": ""}}}}
    with patch.object(bonfire, "get_json", return_value=liste) as appel, patch.object(bonfire.time, "sleep") as pause:
        items = bonfire.CharlotteScraper().scrape(set(), complet=True)
    assert appel.call_args.args[0] == ("https://charlottenc.bonfirehub.com/PublicPortal/"
                                       "getOpenPublicOpportunitiesSectionData")
    pause.assert_called_once_with(4)  # espacement des portails (sinon 429)
    assert [i["id"] for i in items] == ["bonfire-charlottenc-250718"]
    item = items[0]
    assert (item["date_limite"], item["pays"], item["organisation"]) == (DEMAIN, "Etats-Unis", "City of Charlotte")
    assert item["lien"] == "https://charlottenc.bonfirehub.com/opportunities/250718"
    assert item["description"].startswith("Appel 269- 2027-2015 de City of Charlotte.")
    assert bonfire.VictoriaBcScraper.site == "https://victoria.bonfirehub.ca/portal/?tab=openOpportunities"


SPC = f"""<table><tr>
<td class="views-field views-field-field-reference-no- is-active">RFQ26-9990 </td>
<td class="views-field views-field-field-amendment-s-to-procurement"><a href="/procurement/tenders/technical-advisor">Technical Advisor (SI NHEP)</a>
<p>Posting date: <time datetime="2026-11-11T03:56:57+00:00">11 November 2026</time><br/>
Closing Date: <time datetime="{DEMAIN}T12:00:00Z">demain</time></p></td>
<td class="views-field views-field-field-country-for-deliverables">Honiara, Solomon Islands </td>
<td class="views-field views-field-field-division">GEM </td>
<td class="views-field views-field-field-tender-category">Services </td>
<td class="views-field views-field-field-tender-grant-status">Advertised </td></tr>
<tr><td class="views-field views-field-field-reference-no-">RFQ26-9998</td>
<td class="views-field views-field-field-amendment-s-to-procurement"><a href="/procurement/tenders/x">Attribue</a></td>
<td class="views-field views-field-field-tender-grant-status">Awarded</td></tr></table>"""


def test_spc_ne_garde_que_les_avis_annonces():
    (item,) = organisations.SpcScraper().extraire(SPC)
    assert (item["id"], item["titre"], item["pays"]) == ("spc-RFQ26-9990", "Technical Advisor (SI NHEP)",
                                                         "Honiara, Solomon Islands")
    assert (item["date_publication"], item["date_limite"]) == ("2026-11-11", DEMAIN)
    assert item["lien"] == "https://spc.int/procurement/tenders/technical-advisor"


LIBAN = """<table><tr><th>المعرف</th></tr><tr>
<td data-label="المعرف">13742</td>
<td data-label="الجهة الشارية"><div><span> وزارة الدولة لشؤون التنمية الإدارية - OMSAR </span></div></td>
<td data-label="رمز الشراء"> LB-OMSAR-580157-CS-INDV </td>
<td data-label="عنوان الصفقة"><a href="https://www.ppa.gov.lb/ar/tenders/details/13742"><span>←</span> PIU Financial Management Specialist </a></td>
<td data-label="طريقة الشراء"> طلب الاقتراحات للخدمات الاستشارية </td>
<td data-label="أعلنت في"><div><span> الاثنين 30 تشرين الثاني 2026 </span></div></td>
<td data-label="فض العروض في"><div><span> الاثنين 14 كانون الأول 2026 15:00 </span></div></td></tr></table>"""


def test_liban_et_les_mois_levantins():
    d = nationaux.date_levantine
    assert d("الاثنين 14 كانون الأول 2026 15:00") == "2026-12-14"
    assert d("3 كانون الثاني 2027") == "2027-01-03"
    assert d("1 أيار 2026") == "2026-05-01" and d("sans date") == ""
    (item,) = nationaux.LibanScraper().extraire(LIBAN)
    assert (item["id"], item["titre"], item["pays"]) == ("liban-13742", "PIU Financial Management Specialist", "Liban")
    assert (item["date_publication"], item["date_limite"]) == ("2026-11-30", "2026-12-14")
    assert item["organisation"].endswith("OMSAR") and "LB-OMSAR-580157-CS-INDV" in item["description"]


NT = """<div id="tender-search-results" data-total-records="35"><div class="tender-card">
<p class="tender-card__tender-number">Tender NTG25-0230</p>
<p class="tender-card__agency-text">Department of Health</p>
<h3 class="tender-card__title"><a href="/Tender/Details/26584?status=Current">Darwin - Supply of Laundry Products</a></h3>
<div class="tender-card__description"><div class="tender-card__description-text">The Department of Health have a requirement.</div></div>
<div class="tender-card__info-badges"><span class="tender-card__closing-date">Closing 14/12/2026 02:00 PM ACST</span></div>
</div></div>"""


def test_territoire_du_nord():
    (item,) = nationaux.TerritoireDuNordScraper().extraire(NT)
    assert (item["id"], item["organisation"], item["date_limite"]) == ("nt-26584", "Department of Health", "2026-12-14")
    assert item["lien"] == "https://tendersonline.nt.gov.au/Tender/Details/26584"
    assert item["description"].startswith("Appel NTG25-0230. The Department of Health")
    assert nationaux.TerritoireDuNordScraper().extraire("<div></div>") == []


Essais = en_cas_de_test(globals())
