"""Routes : Django ne sert que des API. Le site est le frontend Next.js (frontend/).

API privee (jeton), API applicative des frontends (/api/v1/, DRF), API publique (lecture
seule). Hors API, l'adresse de Django renvoie vers le frontend.

Ordre important : <path:> accepte les barres obliques, donc les routes a suffixe
("api/offres/<id>/decision/") doivent preceder la fiche ("api/offres/<id>/").
"""

from urllib.parse import quote

from django.conf import settings
from django.contrib.auth.decorators import login_not_required
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import path, register_converter
from drf_spectacular.views import SpectacularAPIView

from . import views_api, views_app, views_public


class Catalogue:
    """« secteurs » ou « pays » : tout autre segment ne correspond a aucune route (404)."""
    regex = "secteurs|pays"

    def to_python(self, valeur):
        return valeur

    def to_url(self, valeur):
        return valeur


register_converter(Catalogue, "catalogue")


@login_not_required
def vers_le_site(requete, offre_id=None):
    """L'ancienne interface Django n'existe plus : son adresse mene au frontend.
    Les liens d'offres des anciens emails (/offre/<id>/) menent a la fiche du frontend."""
    return HttpResponseRedirect(settings.FRONTEND_URL + (f"/offres/{quote(offre_id, safe='/')}" if offre_id else "/"))


@login_not_required
def robots(requete):
    """Une API ne s'indexe pas : le site public est le frontend."""
    return HttpResponse("User-agent: *\nDisallow: /\n", content_type="text/plain; charset=utf-8")


urlpatterns = [
    path("", vers_le_site, name="site"),
    path("offre/<path:offre_id>/", vers_le_site, name="ancienne-fiche"),
    path("robots.txt", robots, name="robots"),

    # API : authentification par JETON. Les deux regimes sont volontairement
    # distincts, et servis par deux modules de vues separes. Lecture en GET,
    # decisions en POST -- voir l'en-tete de offres/views_api.py.
    path("api/offres/", views_api.liste, name="offres-liste"),
    path("api/statistiques/", views_api.statistiques, name="statistiques"),
    path("api/sources/", views_api.sources, name="api-sources"),
    path("api/secteurs/", views_api.secteurs, name="api-secteurs"),
    path("api/regions/", views_api.liste_regions, name="api-regions"),
    path("api/carte/points/", views_api.carte_points, name="api-carte-points"),
    path("api/suivi/", views_api.liste_suivi, name="api-suivi"),
    # Ecriture. Meme regle d'ordre que pour l'interface : les routes a
    # suffixe passent avant la fiche, dont <path:> avalerait le suffixe.
    path("api/offres/<path:offre_id>/decision/", views_api.decision, name="api-decision"),
    path("api/offres/<path:offre_id>/echeance/", views_api.echeance, name="api-echeance"),
    path("api/offres/<path:offre_id>/verdict/", views_api.verdict, name="api-verdict"),
    path("api/offres/<path:offre_id>/", views_api.detail, name="offres-detail"),

    # API APPLICATIVE des frontends (Next.js, Flutter), en Django REST Framework :
    # connexion par allauth headless (/_allauth/), puis X-Session-Token.
    # Schéma machine-readable OpenAPI ; Django ne sert pas de documentation HTML.
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="api-v1-schema"),
    path("api/v1/reference/", views_app.reference, name="api-v1-reference"),
    path("api/v1/plans/", views_app.plans, name="api-v1-plans"),
    path("api/v1/moi/", views_app.moi, name="api-v1-moi"),
    path("api/v1/offres/", views_app.offres, name="api-v1-offres"),
    path("api/v1/offres/<path:offre_id>/consulter/", views_app.consulter, name="api-v1-consulter"),
    path("api/v1/offres/<path:offre_id>/resume/<slug:langue>/generer/", views_app.resume_generer,
         name="api-v1-resume-generer"),
    path("api/v1/offres/<path:offre_id>/resume/<slug:langue>/", views_app.resume, name="api-v1-resume"),
    path("api/v1/offres/<path:offre_id>/", views_app.offre, name="api-v1-offre"),
    path("api/v1/carte/points/", views_app.carte_points, name="api-v1-carte-points"),
    path("api/v1/pour-vous/", views_app.pour_vous, name="api-v1-pour-vous"),
    path("api/v1/profil/", views_app.profil, name="api-v1-profil"),
    path("api/v1/profil/perso/", views_app.profil_perso, name="api-v1-profil-perso"),
    path("api/v1/profil/pro/", views_app.profil_pro, name="api-v1-profil-pro"),
    path("api/v1/profil/domaines/", views_app.profil_domaines, name="api-v1-profil-domaines"),
    path("api/v1/profil/preferences/", views_app.profil_preferences, name="api-v1-profil-preferences"),
    path("api/v1/profil/cv/", views_app.profil_cv, name="api-v1-profil-cv"),
    path("api/v1/profil/photo/", views_app.profil_photo, name="api-v1-profil-photo"),
    path("api/v1/notifications/", views_app.notifications, name="api-v1-notifications"),
    path("api/v1/abonnements/", views_app.abonnements, name="api-v1-abonnements"),
    path("api/v1/paiements/", views_app.paiements, name="api-v1-paiements"),
    path("api/v1/paiements/papi/notification/", views_app.papi_notification, name="api-v1-papi-notification"),
    path("api/v1/paiements/<str:reference>/", views_app.paiement, name="api-v1-paiement"),
    # Admin (403 sinon).
    path("api/v1/admin/offres/<path:offre_id>/decision/", views_app.admin_decision,
         name="api-v1-admin-decision"),
    path("api/v1/admin/offres/<path:offre_id>/echeance/", views_app.admin_echeance,
         name="api-v1-admin-echeance"),
    path("api/v1/admin/offres/<path:offre_id>/verdict/", views_app.admin_verdict,
         name="api-v1-admin-verdict"),
    path("api/v1/admin/statistiques/", views_app.admin_statistiques, name="api-v1-admin-statistiques"),
    path("api/v1/admin/sources/", views_app.admin_sources, name="api-v1-admin-sources"),
    path("api/v1/admin/suivi/", views_app.admin_suivi, name="api-v1-admin-suivi"),
    path("api/v1/admin/exporter/", views_app.admin_exporter, name="api-v1-admin-exporter"),
    path("api/v1/admin/utilisateurs/", views_app.admin_utilisateurs, name="api-v1-admin-utilisateurs"),
    path("api/v1/admin/utilisateurs/<int:user_id>/", views_app.admin_utilisateur, name="api-v1-admin-utilisateur"),
    path("api/v1/admin/utilisateurs/<int:user_id>/suspendre/", views_app.admin_utilisateur_suspendre,
         name="api-v1-admin-utilisateur-suspendre"),
    path("api/v1/admin/abonnements/", views_app.admin_abonnements, name="api-v1-admin-abonnements"),
    path("api/v1/admin/abonnements/<int:abonnement_id>/valider/", views_app.admin_abonnement_valider,
         name="api-v1-admin-abonnement-valider"),
    path("api/v1/admin/abonnements/<int:abonnement_id>/refuser/", views_app.admin_abonnement_refuser,
         name="api-v1-admin-abonnement-refuser"),
    path("api/v1/admin/plans/", views_app.admin_plans, name="api-v1-admin-plans"),
    path("api/v1/admin/plans/<int:plan_id>/", views_app.admin_plan, name="api-v1-admin-plan"),
    path("api/v1/admin/taches/", views_app.admin_taches, name="api-v1-admin-taches"),
    path("api/v1/admin/taches/lancer/<slug:nom>/", views_app.admin_tache_lancer,
         name="api-v1-admin-tache-lancer"),
    path("api/v1/admin/taches/toutes/<slug:action>/", views_app.admin_taches_toutes,
         name="api-v1-admin-taches-toutes"),
    path("api/v1/admin/taches/<int:tache_id>/", views_app.admin_tache, name="api-v1-admin-tache"),
    path("api/v1/admin/taches/<int:tache_id>/<slug:action>/", views_app.admin_tache_action,
         name="api-v1-admin-tache-action"),
    path("api/v1/admin/parametres/", views_app.admin_parametres, name="api-v1-admin-parametres"),
    path("api/v1/admin/parametres/collecte/", views_app.admin_parametres_collecte,
         name="api-v1-admin-parametres-collecte"),
    path("api/v1/admin/parametres/email/", views_app.admin_parametres_email,
         name="api-v1-admin-parametres-email"),
    path("api/v1/admin/parametres/email/tester/", views_app.admin_parametres_email_tester,
         name="api-v1-admin-parametres-email-tester"),
    path("api/v1/admin/parametres/publicite/", views_app.admin_parametres_publicite,
         name="api-v1-admin-parametres-publicite"),
    path("api/v1/admin/parametres/pertinence/", views_app.admin_parametres_pertinence,
         name="api-v1-admin-parametres-pertinence"),
    path("api/v1/admin/<catalogue:catalogue>/", views_app.admin_catalogue, name="api-v1-admin-catalogue"),
    path("api/v1/admin/<catalogue:catalogue>/<int:objet_id>/", views_app.admin_catalogue_element,
         name="api-v1-admin-catalogue-element"),
    path("api/v1/admin/<catalogue:catalogue>/<int:objet_id>/basculer/", views_app.admin_catalogue_basculer,
         name="api-v1-admin-catalogue-basculer"),
    path("api/v1/admin/cles/", views_app.admin_cles, name="api-v1-admin-cles"),
    path("api/v1/admin/cles/<int:cle_id>/", views_app.admin_cle, name="api-v1-admin-cle"),

    # API PUBLIQUE : aucune authentification, lecture seule, sans le suivi
    # commercial ni les ecartees. Voir offres/views_public.py et, dans
    # settings.py, API_PUBLIQUE_SOURCES_EXCLUES pour le cadre juridique.
    path("api/public/", views_public.index, name="public-index"),
    path("api/public/offres/", views_public.liste, name="public-offres"),
    path("api/public/statistiques/", views_public.statistiques, name="public-statistiques"),
    path("api/public/sources/", views_public.sources, name="public-sources"),
    path("api/public/secteurs/", views_public.secteurs, name="public-secteurs"),
    path("api/public/regions/", views_public.liste_regions, name="public-regions"),
    path("api/public/lieux/", views_public.lieux, name="public-lieux"),
    path("api/public/carte/points/", views_public.carte_points, name="public-carte-points"),
    path("api/public/offres/<path:offre_id>/", views_public.detail, name="public-offre"),
]
