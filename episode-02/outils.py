"""Épisode 2 : des outils bien décrits et bornés.

À lancer depuis le dossier projet_demo : RACINE est le dossier courant.
"""
import subprocess
from pathlib import Path

RACINE = Path(".").resolve()
INTERDITS = {".env", "id_rsa", "credentials.json"}


def lancer_tests() -> str:
    """Lance pytest et renvoie la fin du résultat."""
    r = subprocess.run(["pytest", "-q"], capture_output=True, text=True)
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

FONCTIONS = {"lancer_tests": lancer_tests, "lire_fichier": lire_fichier}
