"""Épisode 8 : l'agent qui peut corriger le code, sous contrôle.

Usage, depuis projet_demo :
    python ../episode-08/agent.py "Corrige le test qui échoue"
"""
import anthropic
from outils import OUTILS
from securite import CONSIGNE_DONNEES, encadrer, executer

client = anthropic.Anthropic()

SYSTEME = """Tu aides un développeur sur le projet courant.
Lance les tests, lis le code, explique la cause des échecs.
Ne modifie un fichier que si on te le demande.""" + CONSIGNE_DONNEES


def resultat(b) -> dict:
    try:
        contenu, erreur = executer(b.name, b.input), False
    except Exception as e:
        contenu, erreur = f"Erreur : {e}", True
    return {"type": "tool_result", "tool_use_id": b.id,
            "content": encadrer(contenu), "is_error": erreur}


def agent(demande: str, max_etapes: int = 10) -> str:
    msgs = [{"role": "user", "content": demande}]
    for _ in range(max_etapes):
        rep = client.messages.create(
            model="claude-sonnet-5-5", max_tokens=4096,
            system=SYSTEME, tools=OUTILS, messages=msgs)
        msgs.append({"role": "assistant", "content": rep.content})
        if rep.stop_reason != "tool_use":
            return "".join(b.text for b in rep.content if b.type == "text")
        msgs.append({"role": "user", "content": [
            resultat(b) for b in rep.content if b.type == "tool_use"]})
    return "Arrêt : nombre maximal d'étapes atteint"


if __name__ == "__main__":
    import sys
    print(agent(" ".join(sys.argv[1:])))
