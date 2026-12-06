"""Épisode 1 : votre premier agent, une boucle et un outil.

Usage, depuis le dossier projet_demo :
    python ../episode-01/agent.py "Pourquoi mes tests échouent ?"
"""
import anthropic
from outils import OUTILS, FONCTIONS

client = anthropic.Anthropic()  # lit ANTHROPIC_API_KEY


def agent(demande: str) -> str:
    msgs = [{"role": "user", "content": demande}]
    while True:
        rep = client.messages.create(
            model="claude-sonnet-5-5", max_tokens=1024,
            tools=OUTILS, messages=msgs)
        msgs.append({"role": "assistant",
                     "content": rep.content})
        if rep.stop_reason != "tool_use":
            return rep.content[0].text
        msgs.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": b.id,
             "content": FONCTIONS[b.name](**b.input)}
            for b in rep.content if b.type == "tool_use"]})


if __name__ == "__main__":
    import sys
    print(agent(" ".join(sys.argv[1:])))
