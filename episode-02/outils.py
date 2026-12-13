"""Épisode 2 : des outils bien décrits et bornés.

À lancer depuis le dossier projet_demo : RACINE est le dossier courant.
"""
import os
import subprocess
from pathlib import Path

RACINE = Path(".").resolve()
INTERDITS = {".env", "id_rsa", "credentials.json"}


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
    fichier = (RACINE / chemin).resolve()
    # Refuse ce qui sort du projet : ../../etc/passwd
    if not fichier.is_relative_to(RACINE):
        return "Erreur : accès refusé hors du projet"
    if fichier.name in INTERDITS:
        return "Erreur : fichier sensible"
    # Une sortie courte coûte moins de tokens
    return fichier.read_text()[:10_000]


def lire_rapport() -> str:
    """Lit le rapport pytest publié par le workflow « Tests » (en CI)."""
    rapport = RACINE / "rapport.txt"
    if not rapport.exists():
        return "Erreur : rapport.txt absent"
    return rapport.read_text()[-4000:]


OUTILS = [
    {
        "name": "lancer_tests",
        "description": "Lance les tests et renvoie le résumé",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "lire_fichier",
        "description": (
            "Lit un fichier du projet. Utilise-le avant "
            "de proposer une correction de code."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "chemin": {
                    "type": "string",
                    "description": "Ex : src/panier.py",
                },
            },
            "required": ["chemin"],
        },
    },
]

OUTIL_RAPPORT = {
    "name": "lire_rapport",
    "description": "Lit le rapport des tests qui ont échoué en CI",
    "input_schema": {"type": "object", "properties": {}},
}

FONCTIONS = {"lancer_tests": lancer_tests, "lire_fichier": lire_fichier,
             "lire_rapport": lire_rapport}
