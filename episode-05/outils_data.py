"""Épisode 5 : outils BigQuery en lecture seule, avec plafond de coût.

Authentification : gcloud auth application-default login
"""
from functools import cache

from google.cloud import bigquery

PLAFOND = 5 * 10**9  # 5 Go lus au maximum


@cache
def _bq() -> bigquery.Client:
    return bigquery.Client()


def decrire_table(table: str) -> str:
    t = _bq().get_table(table)
    return "\n".join(
        f"{c.name} ({c.field_type}) : {c.description or ''}"
        for c in t.schema)


def executer_sql(sql: str) -> str:
    debut = sql.lstrip().upper()
    if not debut.startswith(("SELECT", "WITH")):
        return "Erreur : lecture seule uniquement"
    # Dry run : BigQuery estime le volume lu sans rien facturer
    essai = _bq().query(sql, job_config=bigquery.QueryJobConfig(
        dry_run=True, use_query_cache=False))
    if essai.total_bytes_processed > PLAFOND:
        go = essai.total_bytes_processed / 1e9
        return f"Erreur : {go:.1f} Go lus, filtrez davantage"
    # Deuxième garde-fou, côté BigQuery cette fois
    config = bigquery.QueryJobConfig(maximum_bytes_billed=PLAFOND)
    job = _bq().query(sql, job_config=config)
    lignes = job.result(max_results=50)
    return "\n".join(str(dict(l)) for l in lignes)


OUTILS = [
    {
        "name": "decrire_table",
        "description": ("Renvoie les colonnes d'une table BigQuery. "
                        "À appeler avant d'écrire une requête."),
        "input_schema": {"type": "object", "properties": {
            "table": {"type": "string",
                      "description": "Ex : dataform.ventes"}},
            "required": ["table"]},
    },
    {
        "name": "executer_sql",
        "description": ("Exécute une requête SELECT BigQuery (lecture seule, "
                        "5 Go maximum, 50 lignes renvoyées)."),
        "input_schema": {"type": "object", "properties": {
            "sql": {"type": "string"}},
            "required": ["sql"]},
    },
]

FONCTIONS = {"decrire_table": decrire_table, "executer_sql": executer_sql}
