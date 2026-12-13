# Agents IA en pratique avec Python

Le code de la série LinkedIn **« Agents IA en pratique avec Python »** de [Rached BEN HASSINE](https://www.linkedin.com/in/rachedbenhassine) ([rachedbenhassine.net](https://rachedbenhassine.net)).

Huit épisodes pour construire des agents utiles au quotidien d'une équipe IT : dev, ops et data. Chaque épisode a son dossier, avec le code des slides et un exemple d'intégration.

| # | Épisode | Dossier | Exemple d'intégration |
|---|---|---|---|
| 1 | Votre premier agent | [`episode-01`](episode-01) | L'agent lancé en ligne de commande |
| 2 | Les outils | [`episode-02`](episode-02) | Diagnostic automatique quand la CI échoue, sans exécuter la branche (GitHub Actions) |
| 3 | Un agent qui relit vos PR | [`episode-03`](episode-03) | Revue postée en commentaire de chaque PR |
| 4 | Un agent d'astreinte | [`episode-04`](episode-04) | Alerte Datadog → webhook FastAPI → diagnostic sur Slack |
| 5 | Un agent qui interroge vos données | [`episode-05`](episode-05) | Application Streamlit sur BigQuery |
| 6 | Orchestrer plusieurs agents | [`episode-06`](episode-06) | Audit quotidien lancé par un DAG Airflow |
| 7 | Observer et maîtriser les coûts | [`episode-07`](episode-07) | Logs JSON et monitor Datadog sur la dépense |
| 8 | Sécuriser et évaluer | [`episode-08`](episode-08) | Évaluations relancées dans la CI à chaque PR |

## Les carrousels

Les slides de chaque épisode, en PDF, sont dans [`slides/`](slides) :

| # | Carrousel |
|---|---|
| 1 | [Votre premier agent en Python](slides/episode-01-votre-premier-agent-en-python.pdf) |
| 2 | [Les outils](slides/episode-02-les-outils.pdf) |
| 3 | [Un agent qui relit vos PR](slides/episode-03-un-agent-qui-relit-vos-pr.pdf) |
| 4 | [Un agent d'astreinte](slides/episode-04-un-agent-dastreinte.pdf) |
| 5 | [Un agent qui interroge vos données](slides/episode-05-un-agent-qui-interroge-vos-donnees.pdf) |
| 6 | [Orchestrer plusieurs agents](slides/episode-06-orchestrer-plusieurs-agents.pdf) |
| 7 | [Observer et maîtriser les coûts](slides/episode-07-observer-et-maitriser-les-couts.pdf) |
| 8 | [Sécuriser et évaluer](slides/episode-08-securiser-et-evaluer.pdf) |

## Démarrer

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # puis renseignez vos clés
set -a && source .env && set +a
```

Il vous faut une clé d'API Anthropic. Les épisodes 4 à 7 demandent aussi Datadog, Slack ou BigQuery, selon l'exemple.

## Le projet de démo

`projet_demo/` est une petite boutique avec **un bug volontaire** : la remise du panier est appliquée deux fois. Un test échoue, c'est normal : c'est ce que l'agent doit trouver.

```bash
cd projet_demo
pytest -q                                              # 1 test échoue
python ../episode-01/agent.py "Pourquoi mes tests échouent ?"
```

Les agents des épisodes 1, 2, 7 et 8 se lancent depuis `projet_demo/` : ils ne peuvent lire que ce dossier.

## Par épisode

| Épisode | Commande |
|---|---|
| 1, 2, 7, 8 | `cd projet_demo && python ../episode-0X/agent.py "Pourquoi mes tests échouent ?"` |
| 3 | `python episode-03/revue.py origin/main` (dans un dépôt avec une branche à relire) |
| 4 | `cd episode-04 && uvicorn app:app --port 8000`, puis un webhook Datadog vers `/alerte` |
| 5 | `cd episode-05 && streamlit run app.py` (après `gcloud auth application-default login`) |
| 6 | `cd projet_demo && python ../episode-06/agents.py "Fais le point sur le code et les erreurs d'hier"` (ou depuis le dépôt à auditer) |
| 7 | Avec traçage : `DD_LLMOBS_ENABLED=1 DD_LLMOBS_ML_APP=agents-demo ddtrace-run python ../episode-07/agent.py "..."` |

Les workflows GitHub Actions sont rangés dans `episode-XX/workflows/` et **ne s'exécutent pas** dans ce dépôt, pour éviter des appels payants à chaque push. Pour en activer un, copiez-le dans `.github/workflows/` et ajoutez le secret `ANTHROPIC_API_KEY` au dépôt.

Le DAG de l'épisode 6 (`episode-06/dags/audit_agents.py`) est écrit pour Airflow 3 : copiez le dossier `episode-06` dans votre dossier de DAGs.

## Tests

```bash
pytest                       # tests du dépôt, avec une API simulée : gratuits
pytest episode-08/evals -v   # évaluations avec la vraie API : quelques centimes
```

## Coûts

Aucun prix n'est écrit dans le code. Pour l'épisode 7, renseignez `PRIX_ENTREE` et `PRIX_SORTIE` (en dollars par million de tokens) depuis la [page de tarifs d'Anthropic](https://www.anthropic.com/pricing). Chaque agent est limité en nombre d'étapes, et celui de l'épisode 7 en budget.

## Sécurité

- Les agents n'exécutent que les outils que vous leur donnez, et ces outils sont bornés (dossier du projet, lecture seule, plafond BigQuery).
- `lancer_tests` n'est **pas** un outil en lecture seule : lancer des tests, c'est exécuter le code du projet, avec les droits du processus. Il est lancé sans hériter des variables d'environnement (clé d'API, jetons), mais ce n'est pas un bac à sable.
- En CI, le job qui détient la clé d'API **n'exécute jamais le code testé** : le workflow `Tests` (sans secret) publie son rapport, et l'agent se contente de le lire avec le code (`episode-02/workflows/`). Il ne tourne pas pour une PR venant d'un fork, avec un jeton GitHub en lecture seule et `persist-credentials: false`.
- Toute action qui modifie quelque chose demande une validation humaine (épisode 8).
- Ne commitez jamais votre `.env`.

## Licence

MIT
