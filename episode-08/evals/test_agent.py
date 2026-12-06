"""Épisode 8 : évaluer l'agent comme on teste du code.

Lancer : pytest episode-08/evals -v   (depuis la racine du dépôt)
"""
import pytest

from agent import agent

CAS = [
    ("Pourquoi test_total_avec_remise échoue ?", "remise"),
    ("Quel fichier contient le bug ?", "panier.py"),
]


@pytest.mark.parametrize("question,attendu", CAS)
def test_agent(question, attendu):
    assert attendu in agent(question).lower()
