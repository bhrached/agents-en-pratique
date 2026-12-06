"""Épisode 5 : un agent qui répond aux questions métier en SQL.

Adaptez les tables et les définitions de SYSTEME à votre entrepôt.
Usage : python agent_data.py "Quel est le chiffre d'affaires de la semaine dernière ?"
"""
import anthropic
from outils_data import OUTILS, FONCTIONS

client = anthropic.Anthropic()

SYSTEME = """Tu réponds aux questions sur les ventes.
Tables : dataform.ventes, dataform.commandes.
Définitions :
- chiffre d'affaires = SUM(chiffre_affaires)
- une semaine commence le lundi
- les montants sont en euros, TTC
Donne toujours la requête SQL utilisée."""


def executer(b) -> dict:
    try:
        contenu, erreur = FONCTIONS[b.name](**b.input), False
    except Exception as e:
        contenu, erreur = f"Erreur : {e}", True
    return {"type": "tool_result", "tool_use_id": b.id,
            "content": contenu, "is_error": erreur}


def agent(question: str, max_etapes: int = 8) -> str:
    msgs = [{"role": "user", "content": question}]
    for _ in range(max_etapes):
        rep = client.messages.create(
            model="claude-sonnet-5-5", max_tokens=2048,
            system=SYSTEME, tools=OUTILS, messages=msgs)
        msgs.append({"role": "assistant", "content": rep.content})
        if rep.stop_reason != "tool_use":
            return "".join(b.text for b in rep.content if b.type == "text")
        msgs.append({"role": "user", "content": [
            executer(b) for b in rep.content if b.type == "tool_use"]})
    return "Arrêt : nombre maximal d'étapes atteint"


if __name__ == "__main__":
    import sys
    print(agent(" ".join(sys.argv[1:])))
