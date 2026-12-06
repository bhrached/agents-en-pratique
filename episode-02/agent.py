"""Épisode 2 : la boucle, avec les erreurs d'outil renvoyées au modèle.

Usage, depuis le dossier projet_demo :
    python ../episode-02/agent.py "Pourquoi mes tests échouent ?"
"""
import anthropic
from outils import OUTILS, FONCTIONS

client = anthropic.Anthropic()  # lit ANTHROPIC_API_KEY


def executer(b) -> dict:
    try:
        contenu = FONCTIONS[b.name](**b.input)
        erreur = False
    except Exception as e:
        contenu, erreur = f"Erreur : {e}", True
    return {
        "type": "tool_result",
        "tool_use_id": b.id,
        "content": contenu,
        "is_error": erreur,
    }


def agent(demande: str, max_etapes: int = 10) -> str:
    msgs = [{"role": "user", "content": demande}]
    for _ in range(max_etapes):
        rep = client.messages.create(
            model="claude-sonnet-5-5", max_tokens=2048,
            tools=OUTILS, messages=msgs)
        msgs.append({"role": "assistant", "content": rep.content})
        if rep.stop_reason != "tool_use":
            return "".join(b.text for b in rep.content if b.type == "text")
        msgs.append({"role": "user", "content": [
            executer(b) for b in rep.content if b.type == "tool_use"]})
    return "Arrêt : nombre maximal d'étapes atteint"


if __name__ == "__main__":
    import sys
    print(agent(" ".join(sys.argv[1:])))
