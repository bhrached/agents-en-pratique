"""Épisode 6 : les boîtes à outils des spécialistes.

CODE et OPS sont des paires (outils, fonctions) prêtes à donner à un agent.
"""
import os
import subprocess
from pathlib import Path

import requests

RACINE = Path(".").resolve()


def lire_fichier(chemin: str) -> str:
    fichier = (RACINE / chemin).resolve()
    if not fichier.is_relative_to(RACINE) or fichier.name == ".env":
        return "Erreur : accès refusé"
    return fichier.read_text()[:10_000]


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


def historique_git(depuis: str = "1 day ago") -> str:
    r = subprocess.run(["git", "log", f"--since={depuis}", "-p", "--stat"],
                       capture_output=True, text=True)
    return r.stdout[:20_000] or "Aucun commit"


def chercher_logs(requete: str, minutes: int = 1440) -> str:
    site = f"https://api.{os.environ.get('DD_SITE', 'datadoghq.eu')}"
    corps = {"filter": {"query": requete, "from": f"now-{minutes}m",
                        "to": "now"}, "page": {"limit": 50}}
    r = requests.post(f"{site}/api/v2/logs/events/search", json=corps,
                      headers={"DD-API-KEY": os.environ["DD_API_KEY"],
                               "DD-APPLICATION-KEY": os.environ["DD_APP_KEY"]},
                      timeout=30)
    r.raise_for_status()
    return "\n".join(e["attributes"].get("message", "")
                     for e in r.json()["data"])[:8000]


def _outil(nom, description, proprietes=None, requis=()):
    return {"name": nom, "description": description,
            "input_schema": {"type": "object",
                             "properties": proprietes or {},
                             "required": list(requis)}}


CODE = (
    [_outil("lire_fichier", "Lit un fichier du projet",
            {"chemin": {"type": "string"}}, ["chemin"]),
     _outil("lancer_tests", "Lance pytest et renvoie le résumé"),
     _outil("historique_git", "Commits récents avec leur diff",
            {"depuis": {"type": "string",
                        "description": "Ex : 1 day ago"}})],
    {"lire_fichier": lire_fichier, "lancer_tests": lancer_tests,
     "historique_git": historique_git},
)

OPS = (
    [_outil("chercher_logs", "Cherche des logs Datadog",
            {"requete": {"type": "string"},
             "minutes": {"type": "integer"}}, ["requete"])],
    {"chercher_logs": chercher_logs},
)
