"""Épisode 1 : un seul outil, lancer les tests."""
import subprocess


def lancer_tests() -> str:
    """Lance pytest et renvoie la fin du résultat."""
    r = subprocess.run(["pytest", "-q"],
                       capture_output=True, text=True)
    return r.stdout[-2000:]


# Ce que le modèle voit
OUTILS = [{
    "name": "lancer_tests",
    "description": "Lance les tests et renvoie le résumé",
    "input_schema": {"type": "object", "properties": {}},
}]

# Ce que votre code exécute
FONCTIONS = {"lancer_tests": lancer_tests}
