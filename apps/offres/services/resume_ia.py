"""Resume d'une offre par l'IA (Ollama sur le VPS), dans la langue de l'utilisateur.

La generation prend ~20 s sur le processeur du VPS : elle part dans un fil en arriere-plan
(gunicorn coupe une requete a 60 s) et le frontend relit le statut. Chaque resume est garde
par offre et par langue (ResumeIA) : seul le premier clic attend.
"""

import json
import logging
import re
import threading
from datetime import timedelta

import requests
from django.conf import settings
from django.db import connection, transaction
from django.utils import timezone

from apps.offres.models import ResumeIA

log = logging.getLogger(__name__)

#: Les langues du frontend, ecrites dans leur langue pour l'invite.
LANGUES = {"fr": "français", "en": "English", "ar": "العربية", "it": "italiano", "es": "español",
           "de": "Deutsch", "pt": "português", "ru": "русский", "zh": "中文", "ja": "日本語",
           "hi": "हिन्दी", "tr": "Türkçe", "nl": "Nederlands", "sw": "Kiswahili"}
#: Au-dela, une generation « en cours » est tenue pour perdue (processus redemarre).
PERIME = timedelta(minutes=5)
#: Assez pour l'essentiel d'une annonce sans depasser le contexte (num_ctx) du petit modele.
DESCRIPTION_MAX = 6000


def demarrer(offre, langue: str) -> ResumeIA:
    """Le resume s'il existe ou se prepare ; sinon lance sa generation en arriere-plan."""
    with transaction.atomic():
        resume, cree = ResumeIA.objects.select_for_update().get_or_create(offre=offre, langue=langue)
        perime = resume.statut == ResumeIA.EN_COURS and resume.maj_le < timezone.now() - PERIME
        if not (cree or resume.statut == ResumeIA.ECHEC or perime):
            return resume
        resume.statut, resume.contenu = ResumeIA.EN_COURS, {}
        resume.save()
    # Apres le commit : le fil doit voir la ligne.
    transaction.on_commit(lambda: threading.Thread(target=generer, args=(resume.pk,), daemon=True).start())
    return resume


#: Reponse structuree (sortie JSON contrainte d'Ollama) : les titres des sections viennent
#: des traductions du frontend, le modele n'ecrit que le contenu.
SCHEMA = {"type": "object", "required": ["resume", "missions", "conditions", "pratique"], "properties": {
    "resume": {"type": "string"}, "missions": {"type": "array", "items": {"type": "string"}},
    "conditions": {"type": "array", "items": {"type": "string"}}, "pratique": {"type": "array", "items": {"type": "string"}}}}
LISTES = ("missions", "conditions", "pratique")
#: Langues a ecriture propre : le petit modele y retombe souvent en anglais, ce qui se voit.
ECRITURES = {"ar": "\u0600-\u06ff", "ru": "\u0400-\u04ff", "zh": "\u4e00-\u9fff",
             "ja": "\u3040-\u30ff\u4e00-\u9fff", "hi": "\u0900-\u097f"}


def _ollama(systeme: str, demande: str) -> dict:
    reponse = requests.post(f"{settings.OLLAMA_BASE_URL}/api/chat", timeout=300, json={
        "model": settings.OLLAMA_MODEL, "format": SCHEMA, "stream": False,
        "messages": [{"role": "system", "content": systeme}, {"role": "user", "content": demande}],
        "options": {"num_predict": 700, "num_ctx": 4096, "temperature": 0.2}})
    reponse.raise_for_status()
    return json.loads(reponse.json()["message"]["content"])


def propre(contenu: dict) -> dict:
    """Champs attendus seulement, sans les gabarits « [a completer] » du petit modele."""
    # shortcut: gabarits retires a la main ; un modele plus grand n'en laisserait pas.
    net = lambda texte: re.sub(r"\[[^\]\n]{3,200}\]", "", str(texte)).strip()
    resultat = {"resume": net(contenu.get("resume") or "")}
    for cle in LISTES:
        resultat[cle] = [x for x in map(net, contenu.get(cle) or []) if x][:6]
    if not resultat["resume"] and not any(resultat[c] for c in LISTES):
        raise ValueError("resume vide")
    return resultat


def bonne_ecriture(contenu: dict, langue: str) -> bool:
    texte = " ".join([contenu["resume"], *(x for c in LISTES for x in contenu[c])])
    lettres = sum(c.isalpha() for c in texte)
    return len(re.findall(f"[{ECRITURES[langue]}]", texte)) >= 0.3 * max(lettres, 1)


def resumer(offre, langue: str) -> dict:
    """Resume dans la langue demandee ; pour une ecriture que le modele a ratee, une passe de
    traduction du resume (court, donc a sa portee) rattrape."""
    nom = LANGUES[langue]
    annonce = (f"{offre.titre}\n{offre.organisation or ''}, {offre.pays or ''}. Deadline: {offre.date_limite or '-'}\n\n"
               f"{(offre.description or '')[:DESCRIPTION_MAX]}")
    # Consignes APRES l'annonce : le petit modele suit mieux ce qu'il vient de lire.
    contenu = propre(_ollama(
        f"You summarize job and tender notices. You always write in {nom}.",
        f"NOTICE:\n{annonce}\n\n---\nSummarize the notice above in {nom}. JSON fields: resume (2 sentences: what "
        "and who), missions (3-5 short items: main tasks or deliverables), conditions (3-5 short items: profile, "
        "eligibility, documents), pratique (place, dates, deadline, how to apply). Invent nothing. "
        f"Write every value in {nom}, translating from the original language."))
    if langue in ECRITURES and not bonne_ecriture(contenu, langue):
        contenu = propre(_ollama(f"You are a translator. You translate into {nom}.",
                                 f"Translate every value of this JSON into {nom}. Keep the same keys.\n"
                                 + json.dumps(contenu, ensure_ascii=False)))
    return contenu


def generer(pk: int):
    """Corps du fil : resume l'offre et enregistre le resultat (ou l'echec)."""
    try:
        resume = ResumeIA.objects.select_related("offre").get(pk=pk)
        contenu = resumer(resume.offre, resume.langue)
        ResumeIA.objects.filter(pk=pk).update(statut=ResumeIA.PRET, contenu=contenu, modele=settings.OLLAMA_MODEL,
                                              maj_le=timezone.now())
    except Exception as exc:
        log.warning("Resume IA %s en echec : %s", pk, exc)
        ResumeIA.objects.filter(pk=pk).update(statut=ResumeIA.ECHEC, maj_le=timezone.now())
    finally:
        if threading.current_thread() is not threading.main_thread():
            connection.close()  # le fil a ouvert sa propre connexion a la base
