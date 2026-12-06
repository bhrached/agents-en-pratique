"""Épisode 4 : publier le diagnostic dans Slack (Incoming Webhook)."""
import os

import requests


def publier(texte: str) -> None:
    requests.post(os.environ["SLACK_WEBHOOK_URL"],
                  json={"text": texte}, timeout=10)
