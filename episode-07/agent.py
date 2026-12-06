"""Épisode 7 : un agent plafonné en étapes et en budget, avec cache de prompt.

Usage, depuis projet_demo, avec traçage Datadog LLM Observability :
    DD_LLMOBS_ENABLED=1 DD_LLMOBS_ML_APP=agents-demo \\
    ddtrace-run python ../episode-07/agent.py "Pourquoi mes tests échouent ?"
"""
import anthropic
from outils import OUTILS, FONCTIONS
from suivi import cout, journaliser

client = anthropic.Anthropic()

MAX_ETAPES, BUDGET = 10, 0.50  # étapes, dollars

# Le cache ne sert qu'au-delà d'une longueur minimale de prompt (voir la doc) :
# il est utile pour un prompt système long, pas pour celui-ci.
SYSTEME = """Tu aides un développeur à comprendre pourquoi ses tests échouent.
Lance les tests, lis les fichiers utiles, puis explique la cause
et propose une correction précise."""


def agent(demande: str) -> str:
    msgs = [{"role": "user", "content": demande}]
    total, etape = 0.0, 0
    try:
        for etape in range(MAX_ETAPES):
            rep = client.messages.create(
                model="claude-sonnet-5-5", max_tokens=2048,
                system=[{"type": "text", "text": SYSTEME,
                         "cache_control": {"type": "ephemeral"}}],
                tools=OUTILS, messages=msgs)
            total += cout(rep.usage)
            if total > BUDGET:
                return f"Arrêt : budget dépassé ({total:.2f} $)"
            msgs.append({"role": "assistant", "content": rep.content})
            if rep.stop_reason != "tool_use":
                return "".join(b.text for b in rep.content
                               if b.type == "text")
            msgs.append({"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": b.id,
                 "content": FONCTIONS[b.name](**b.input)}
                for b in rep.content if b.type == "tool_use"]})
        return "Arrêt : nombre maximal d'étapes atteint"
    finally:
        journaliser("astreinte", etape + 1, total)


if __name__ == "__main__":
    import sys
    print(agent(" ".join(sys.argv[1:])))
