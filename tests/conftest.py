"""Tests sans API : un faux client rejoue des réponses écrites à l'avance."""
import importlib
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

RACINE = Path(__file__).resolve().parents[1]
DEMO = RACINE / "projet_demo"
# Les modules de chaque épisode portent les mêmes noms : on les recharge
LOCAUX = {"agent", "outils", "outils_ops", "outils_data", "agent_astreinte",
          "agent_data", "agents", "revue", "diagnostic_ci", "securite", "suivi", "slack", "app"}

os.environ.setdefault("ANTHROPIC_API_KEY", "test")
os.environ.setdefault("PRIX_ENTREE", "3")
os.environ.setdefault("PRIX_SORTIE", "15")


def texte(t):
    return SimpleNamespace(type="text", text=t)


def appel(nom, id_="t1", **entrees):
    return SimpleNamespace(type="tool_use", id=id_, name=nom, input=entrees)


def reponse(*blocs, entree=100, sortie=50):
    stop = "tool_use" if any(b.type == "tool_use" for b in blocs) else "end_turn"
    usage = SimpleNamespace(input_tokens=entree, output_tokens=sortie,
                            cache_creation_input_tokens=0,
                            cache_read_input_tokens=0)
    return SimpleNamespace(content=list(blocs), stop_reason=stop, usage=usage)


class FauxClient:
    def __init__(self, *reponses):
        self.reponses = list(reponses)
        self.appels = []
        self.messages = self

    def create(self, **kwargs):
        # copie : la boucle continue d'ajouter des messages à la même liste
        self.appels.append({**kwargs, "messages": list(kwargs["messages"])})
        return self.reponses.pop(0)


@pytest.fixture
def charger(monkeypatch):
    """charger(1, "agent") importe episode-01/agent.py depuis projet_demo."""
    monkeypatch.chdir(DEMO)

    def _charger(episode, module):
        for nom in LOCAUX:
            sys.modules.pop(nom, None)
        dossier = str(RACINE / f"episode-{episode:02d}")
        monkeypatch.syspath_prepend(dossier)
        return importlib.import_module(module)

    yield _charger
    for nom in LOCAUX:
        sys.modules.pop(nom, None)
