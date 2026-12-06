"""Épisode 4 : l'agent d'astreinte. Il enquête, il n'agit jamais.

Usage : python agent_astreinte.py "Alerte : taux d'erreur élevé sur paiement"
"""
import anthropic
from outils_ops import OUTILS, FONCTIONS

client = anthropic.Anthropic()

SYSTEME = """Tu es ingénieur d'astreinte.
1. Lis l'alerte, puis les logs du service concerné.
2. Vérifie s'il y a eu un déploiement récent.
3. Donne la cause la plus probable et cite
   les lignes de log qui la prouvent.
4. Propose une action, sans jamais l'exécuter.
Si les preuves manquent, dis-le clairement."""


def executer(b) -> dict:
    try:
        contenu, erreur = FONCTIONS[b.name](**b.input), False
    except Exception as e:
        contenu, erreur = f"Erreur : {e}", True
    return {"type": "tool_result", "tool_use_id": b.id,
            "content": contenu, "is_error": erreur}


def agent(demande: str, max_etapes: int = 8) -> str:
    msgs = [{"role": "user", "content": demande}]
    for _ in range(max_etapes):
        rep = client.messages.create(
            model="claude-sonnet-5-5", max_tokens=2048,
            system=SYSTEME, tools=OUTILS, messages=msgs)
        msgs.append({"role": "assistant", "content": rep.content})
        if rep.stop_reason != "tool_use":
            return "".join(b.text for b in rep.content if b.type == "text")
        msgs.append({"role": "user", "content": [
            executer(b) for b in rep.content if b.type == "tool_use"]})
    return "Arrêt : enquête trop longue, à reprendre à la main"


if __name__ == "__main__":
    import sys
    print(agent(" ".join(sys.argv[1:])))
