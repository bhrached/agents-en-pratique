"""Épisode 6 : orchestrer plusieurs agents.

Un chef reçoit la demande et délègue à des spécialistes, en parallèle.
Usage, depuis le dépôt à auditer :
    python agents.py "Fais le point sur la qualité du code et les erreurs d'hier"
"""
from concurrent.futures import ThreadPoolExecutor

import anthropic
from outils import CODE, OPS

client = anthropic.Anthropic()
MODELE = "claude-sonnet-5-5"


def executer_outils(blocs, fonctions):
    """Exécute en parallèle tous les appels d'outil d'une même réponse."""
    appels = [b for b in blocs if b.type == "tool_use"]

    def lancer(b):
        try:
            return fonctions[b.name](**b.input), False
        except Exception as e:
            return f"Erreur : {e}", True

    with ThreadPoolExecutor() as pool:
        sorties = list(pool.map(lancer, appels))
    return [{"type": "tool_result", "tool_use_id": b.id,
             "content": s, "is_error": err}
            for b, (s, err) in zip(appels, sorties)]


def boucle(demande, systeme, outils, fonctions, max_etapes=10):
    """La boucle générique : chaque agent n'est qu'un jeu de paramètres."""
    msgs = [{"role": "user", "content": demande}]
    for _ in range(max_etapes):
        rep = client.messages.create(
            model=MODELE, max_tokens=2048,
            system=systeme, tools=outils, messages=msgs)
        msgs.append({"role": "assistant", "content": rep.content})
        if rep.stop_reason != "tool_use":
            return "".join(b.text for b in rep.content if b.type == "text")
        msgs.append({"role": "user",
                     "content": executer_outils(rep.content, fonctions)})
    return "Arrêt : nombre maximal d'étapes atteint"


# nom : (prompt système, outils, fonctions)
SPECIALISTES = {
    "relecteur": ("Tu relis du code.", *CODE),
    "testeur": ("Tu écris des tests pytest.", *CODE),
    "ops": ("Tu analyses logs et métriques.", *OPS),
}


def deleguer(specialiste: str, tache: str) -> str:
    systeme, outils, fonctions = SPECIALISTES[specialiste]
    return boucle(tache, systeme, outils, fonctions)


DELEGUER = {"name": "deleguer",
    "description": "Confie une tâche à un spécialiste",
    "input_schema": {"type": "object", "properties": {
        "specialiste": {"enum": list(SPECIALISTES)},
        "tache": {"type": "string"}},
        "required": ["specialiste", "tache"]}}

SYSTEME_CHEF = """Tu coordonnes une équipe de spécialistes.
Découpe la demande en tâches indépendantes et délègue-les,
plusieurs à la fois si possible. Puis fais une synthèse courte."""


def chef(demande: str) -> str:
    return boucle(demande, SYSTEME_CHEF, [DELEGUER], {"deleguer": deleguer})


def synthese(resultats: list[str]) -> str:
    rep = client.messages.create(
        model=MODELE, max_tokens=1024,
        messages=[{"role": "user", "content":
                   "Fais une synthèse en 5 points de ces rapports :\n\n"
                   + "\n\n---\n\n".join(resultats)}])
    return "".join(b.text for b in rep.content if b.type == "text")


if __name__ == "__main__":
    import sys
    print(chef(" ".join(sys.argv[1:])))
