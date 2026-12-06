"""Épisode 6 : un audit quotidien orchestré par Airflow (3.x).

Chaque tâche lance un spécialiste ; Airflow gère reprises et parallélisme.
Variables à définir pour les workers : ANTHROPIC_API_KEY, DD_API_KEY, DD_APP_KEY.
"""
import sys
from pathlib import Path

import pendulum
from airflow.sdk import dag, task

# agents.py et outils.py sont dans le dossier parent de dags/
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

TACHES = [
    {"specialiste": "ops", "tache": "Erreurs des 24 h"},
    {"specialiste": "relecteur", "tache": "Commits d'hier"},
]


@dag(schedule="@daily", catchup=False,
     start_date=pendulum.datetime(2026, 1, 1, tz="Europe/Paris"))
def audit_agents():
    @task(retries=2)
    def executer(t: dict) -> str:
        from agents import deleguer  # import au runtime : parsing rapide
        return deleguer(t["specialiste"], t["tache"])

    @task
    def rapport(resultats):
        from agents import synthese
        print(synthese(list(resultats)))

    rapport(executer.expand(t=TACHES))


audit_agents()
