"""Épisode 4 : les outils de l'agent d'astreinte (API Datadog, lecture seule).

Variables : DD_API_KEY, DD_APP_KEY, et DD_SITE (par défaut datadoghq.eu).
"""
import os

import requests

SITE = f"https://api.{os.environ.get('DD_SITE', 'datadoghq.eu')}"


def _entetes() -> dict:
    return {"DD-API-KEY": os.environ["DD_API_KEY"],
            "DD-APPLICATION-KEY": os.environ["DD_APP_KEY"]}


def chercher_logs(requete: str, minutes: int = 15) -> str:
    filtre = {"query": requete, "from": f"now-{minutes}m", "to": "now"}
    corps = {"filter": filtre, "page": {"limit": 50}}
    r = requests.post(f"{SITE}/api/v2/logs/events/search", json=corps,
                      headers=_entetes(), timeout=30)
    r.raise_for_status()
    msgs = [e["attributes"].get("message", "") for e in r.json()["data"]]
    return "\n".join(msgs)[:8000] or "Aucun log trouvé"


def chercher_evenements(requete: str, heures: int = 6) -> str:
    """Événements Datadog (ex. déploiements) sur les dernières heures."""
    corps = {"filter": {"query": requete, "from": f"now-{heures}h",
                        "to": "now"},
             "page": {"limit": 20}}
    r = requests.post(f"{SITE}/api/v2/events/search", json=corps,
                      headers=_entetes(), timeout=30)
    r.raise_for_status()
    lignes = []
    for e in r.json().get("data", []):
        a = e.get("attributes", {})
        titre = a.get("attributes", {}).get("title") or a.get("message", "")
        lignes.append(f"{a.get('timestamp', '')} {titre}")
    return "\n".join(lignes)[:4000] or "Aucun événement trouvé"


OUTILS = [
    {
        "name": "chercher_logs",
        "description": ("Cherche des logs Datadog. Syntaxe de recherche "
                        "Datadog, ex : service:paiement status:error"),
        "input_schema": {"type": "object", "properties": {
            "requete": {"type": "string"},
            "minutes": {"type": "integer",
                        "description": "Fenêtre en minutes (défaut 15)"}},
            "required": ["requete"]},
    },
    {
        "name": "chercher_evenements",
        "description": ("Cherche des événements Datadog, par exemple les "
                        "déploiements récents : source:github service:paiement"),
        "input_schema": {"type": "object", "properties": {
            "requete": {"type": "string"},
            "heures": {"type": "integer"}},
            "required": ["requete"]},
    },
]

FONCTIONS = {"chercher_logs": chercher_logs,
             "chercher_evenements": chercher_evenements}
