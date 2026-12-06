"""Épisode 7 : mesurer le coût d'un agent.

Les prix ne sont pas codés en dur : renseignez-les depuis la page de tarifs
officielle d'Anthropic, en dollars par million de tokens.
"""
import json
import os

PRIX_ENTREE = float(os.environ["PRIX_ENTREE"])
PRIX_SORTIE = float(os.environ["PRIX_SORTIE"])
# Le cache a ses propres tarifs. Sans valeur, on compte au prix d'entrée
# (approximation à remplacer par les vrais prix).
PRIX_CACHE_ECRITURE = float(os.environ.get("PRIX_CACHE_ECRITURE", PRIX_ENTREE))
PRIX_CACHE_LECTURE = float(os.environ.get("PRIX_CACHE_LECTURE", PRIX_ENTREE))


def cout(usage) -> float:
    """Coût en dollars d'un appel, à partir de rep.usage."""
    ecrit = getattr(usage, "cache_creation_input_tokens", 0) or 0
    lu = getattr(usage, "cache_read_input_tokens", 0) or 0
    return (usage.input_tokens * PRIX_ENTREE
            + usage.output_tokens * PRIX_SORTIE
            + ecrit * PRIX_CACHE_ECRITURE
            + lu * PRIX_CACHE_LECTURE) / 1e6


def journaliser(agent: str, etapes: int, total: float) -> None:
    """Une ligne JSON par demande : Datadog la parse automatiquement."""
    log = {"message": "demande terminée", "agent": agent,
           "etapes": etapes, "cout_usd": round(total, 4)}
    print(json.dumps(log, ensure_ascii=False))
