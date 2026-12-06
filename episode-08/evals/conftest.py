"""Les évaluations appellent la vraie API : elles coûtent quelques centimes.

Elles tournent dans projet_demo et sont ignorées sans ANTHROPIC_API_KEY.
"""
import os
import sys
from pathlib import Path

import pytest

EPISODE = Path(__file__).resolve().parents[1]
DEMO = EPISODE.parent / "projet_demo"


def pytest_collection_modifyitems(config, items):
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sauter = pytest.mark.skip(reason="ANTHROPIC_API_KEY absente")
        for item in items:
            item.add_marker(sauter)


@pytest.fixture(autouse=True)
def dans_projet_demo(monkeypatch):
    monkeypatch.chdir(DEMO)


sys.path.insert(0, str(EPISODE))
os.chdir(DEMO)  # RACINE des outils est fixée à l'import
