"""Épisode 4 : le webhook que Datadog appelle quand un monitor se déclenche.

Lancer : uvicorn app:app --port 8000
Dans Datadog (Integrations > Webhooks), URL : https://<votre-hôte>/alerte
Payload : {"titre": "$EVENT_TITLE", "tags": "$TAGS"}
"""
from fastapi import BackgroundTasks, FastAPI

from agent_astreinte import agent
from slack import publier

app = FastAPI()


@app.post("/alerte")
def alerte(payload: dict, taches: BackgroundTasks):
    # On répond tout de suite à Datadog, l'enquête tourne en arrière-plan
    taches.add_task(enqueter, payload)
    return {"statut": "reçu"}


def enqueter(payload: dict):
    demande = (f"Alerte : {payload['titre']}\n"
               f"Tags : {payload['tags']}")
    publier(f"🔎 *{payload['titre']}*\n{agent(demande)}")
