from django.conf import settings
from django.contrib import admin
from django.contrib.auth.decorators import login_not_required
from django.http import JsonResponse
from django.urls import include, path, re_path
from django.views.static import serve


def adresse_inconnue(requete, exception=None, **_):  # ** : le <path:chemin_inconnu> du filet
    """404 en JSON : Django ne sert plus de pages, le site est le frontend Next.js."""
    return JsonResponse({"erreur": "Adresse inconnue. Le site est le frontend ; l'API est sous /api/."},
                        status=404)


urlpatterns = [
    path("admin/", admin.site.urls),
    # HEADLESS_ONLY : il n'en reste que le retour des fournisseurs (Google).
    path("comptes/", include("allauth.urls")),
    # Connexion des frontends en JSON (allauth headless), voir apps/offres/views_app.py.
    path("_allauth/", include("allauth.headless.urls")),
    path("", include("apps.offres.urls")),
    # Même en développement, une URL hors API ne doit pas déclencher la page 404 HTML de Django.
    path("<path:chemin_inconnu>", adresse_inconnue),
]

if not settings.DEBUG:
    # Les fichiers statiques du seul écran Django conservé : l'administration.
    urlpatterns.insert(0, re_path(r"^static/(?P<path>.*)$", login_not_required(serve),
                                  {"document_root": settings.STATIC_ROOT}))


handler404 = adresse_inconnue
