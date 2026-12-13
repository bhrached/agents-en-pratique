"""Épisode 8 : les outils, dont un qui modifie le projet (donc sensible).

À lancer depuis le dossier projet_demo.
"""
import os
import subprocess
from pathlib import Path

RACINE = Path(".").resolve()
INTERDITS = {".env", "id_rsa", "credentials.json"}


def _chemin_sur(chemin: str) -> Path:
    fichier = (RACINE / chemin).resolve()
    if not fichier.is_relative_to(RACINE) or fichier.name in INTERDITS:
        raise PermissionError(f"accès refusé : {chemin}")
    return fichier


def lancer_tests() -> str:
    """Lance pytest et renvoie la fin du résultat.

    Attention : ce n'est PAS un outil en lecture seule. Lancer les tests,
    c'est exécuter le code du projet, avec les droits du processus.
    On le lance donc sans hériter de l'environnement (clé d'API, jetons…),
    et jamais sur du code non fiable (PR externe) : voir l'épisode 8.
    """
    env = {"PATH": os.environ.get("PATH", ""), "LANG": "C.UTF-8"}
    r = subprocess.run(["pytest", "-q", "-p", "no:cacheprovider"],
                       capture_output=True, text=True, env=env)
    return r.stdout[-2000:]


def lire_fichier(chemin: str) -> str:
    return _chemin_sur(chemin).read_text()[:10_000]


def ecrire_fichier(chemin: str, contenu: str) -> str:
    _chemin_sur(chemin).write_text(contenu)
    return f"{chemin} écrit ({len(contenu)} caractères)"


def _outil(nom, description, proprietes=None, requis=()):
    return {"name": nom, "description": description,
            "input_schema": {"type": "object",
                             "properties": proprietes or {},
                             "required": list(requis)}}


OUTILS = [
    _outil("lancer_tests", "Lance les tests et renvoie le résumé"),
    _outil("lire_fichier", "Lit un fichier du projet",
           {"chemin": {"type": "string"}}, ["chemin"]),
    _outil("ecrire_fichier",
           "Remplace le contenu d'un fichier (demande une validation humaine)",
           {"chemin": {"type": "string"}, "contenu": {"type": "string"}},
           ["chemin", "contenu"]),
]

FONCTIONS = {"lancer_tests": lancer_tests, "lire_fichier": lire_fichier,
             "ecrire_fichier": ecrire_fichier}
