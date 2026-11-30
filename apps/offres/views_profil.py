"""Compte, partage par l'API (views_app) : dépôt du CV, résumé du profil, demande de plan.

Les fichiers (CV, photo) ne sortent que par `cv` et `photo`, qui vérifient que
le demandeur est le propriétaire ou un admin.
"""

import os

from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .comptes import est_admin
from .fichiers import TYPES_PHOTO
from .models import Abonnement, Preferences, Profil
from .services import geo


def deposer_cv(fiche, fichier):
    """Remplace le CV du profil (l'ancien fichier est effacé du disque)."""
    if fiche.cv:
        fiche.cv.delete(save=False)
    fiche.cv = fichier
    fiche.cv_nom = os.path.basename(fichier.name)[:255]
    fiche.cv_depose_le = timezone.now()
    fiche.save()


def supprimer_cv(fiche) -> bool:
    if not fiche.cv:
        return False
    fiche.cv.delete(save=False)
    fiche.cv_nom, fiche.cv_depose_le = "", None
    fiche.save()
    return True


def _profil_visible(requete, user_id):
    # 404 et non 403 : on ne confirme pas qu'un autre compte a deposé un fichier.
    if requete.user.pk != user_id and not est_admin(requete.user):
        raise Http404
    return get_object_or_404(Profil, user_id=user_id)


def cv(requete, user_id):
    fiche = _profil_visible(requete, user_id)
    if not fiche.cv:
        raise Http404
    nom = fiche.cv_nom or "cv" + os.path.splitext(fiche.cv.name)[1]
    return FileResponse(fiche.cv.open("rb"), as_attachment=True, filename=nom)


def photo(requete, user_id):
    fiche = _profil_visible(requete, user_id)
    if not fiche.photo:
        raise Http404
    ext = os.path.splitext(fiche.photo.name)[1].lower()
    reponse = FileResponse(fiche.photo.open("rb"), content_type=TYPES_PHOTO.get(ext))
    reponse["Cache-Control"] = "private, max-age=3600"
    return reponse


def _resume(user) -> list:
    """Les critères en clair, pour dire à l'utilisateur sur quoi portent ses suggestions."""
    fiche, prefs = Profil.de(user), Preferences.de(user)
    lieux = [p.nom for p in prefs.pays.all()] + [geo.LIBELLE.get(r, r) for r in prefs.regions]
    lieux += [v for v in prefs.villes.split(", ") if v]
    if not lieux and fiche.pays_id:
        lieux = [f"{fiche.pays.nom} (pays de résidence)"]
    types = [libelle for code, libelle in Preferences.TYPES if code in prefs.types_offres]
    return [(titre, valeurs) for titre, valeurs in (
        ("Lieux", lieux),
        ("Domaines", [s.nom for s in fiche.secteurs.all()]),
        ("Catégories", [c.nom for c in fiche.categories.all()]),
        ("Compétences", [c.nom for c in fiche.competences.all()]),
        ("Mots-clés", [m for m in fiche.mots_cles.split(", ") if m]),
        ("Types", types or ["Marchés et postes"]),
    ) if valeurs]


def demander_plan(user, plan):
    """Crée la demande d'abonnement ; une seule en attente à la fois."""
    if user.abonnements.filter(statut=Abonnement.EN_ATTENTE).exists():
        raise ValueError("Vous avez déjà une demande en attente de validation.")
    return Abonnement.objects.create(user=user, plan=plan)


