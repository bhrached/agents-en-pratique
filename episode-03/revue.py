"""Épisode 3 : un agent qui relit vos pull requests.

Usage, à la racine d'un dépôt git :
    python revue.py origin/main > revue.md
"""
import subprocess

import anthropic

client = anthropic.Anthropic()  # lit ANTHROPIC_API_KEY

SYSTEME = """Tu es un relecteur de code senior.
Signale uniquement les vrais problèmes :
bugs, sécurité, tests manquants.
Pour chacun : fichier, ligne, gravité, correction.
Ne commente pas le formatage : le linter s'en charge.
Si la PR est correcte, dis-le en une phrase."""

REVUE = {
    "name": "publier_revue",
    "description": "Publie les commentaires de la revue",
    "input_schema": {"type": "object", "properties": {
        "commentaires": {"type": "array", "items": {
            "type": "object", "properties": {
                "fichier": {"type": "string"},
                "ligne": {"type": "integer"},
                "gravite": {"enum": ["bloquant", "mineur"]},
                "message": {"type": "string"}},
            "required": ["fichier", "gravite", "message"]}}},
        "required": ["commentaires"]}}


def lire_diff(base: str = "origin/main") -> str:
    r = subprocess.run(
        ["git", "diff", f"{base}...HEAD"],
        capture_output=True, text=True, check=True)
    return r.stdout[:30_000]


def relire(diff: str) -> str:
    rep = client.messages.create(
        model="claude-sonnet-5-5", max_tokens=4096,
        system=SYSTEME, tools=[REVUE],
        tool_choice={"type": "tool", "name": "publier_revue"},
        messages=[{"role": "user", "content": diff}])
    revue = next(b.input for b in rep.content if b.type == "tool_use")
    lignes = []
    for c in revue["commentaires"]:
        ligne = f":{c['ligne']}" if c.get("ligne") else ""
        lignes.append(f"- **{c['gravite']}** `{c['fichier']}{ligne}` : "
                      f"{c['message']}")
    return "\n".join(lignes) or "Rien à signaler ✅"


if __name__ == "__main__":
    import sys
    base = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
    diff = lire_diff(base)
    print(relire(diff) if diff.strip() else "Aucune modification à relire.")
