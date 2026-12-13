import json
from types import SimpleNamespace
from unittest import mock

import pytest

from conftest import FauxClient, appel, reponse, texte


# --- Épisode 1 : la boucle -------------------------------------------------

def test_ep1_la_boucle_execute_l_outil_puis_repond(charger):
    m = charger(1, "agent")
    m.client = FauxClient(reponse(appel("lancer_tests")),
                          reponse(texte("La remise est appliquée deux fois.")))
    assert "remise" in m.agent("Pourquoi mes tests échouent ?")
    resultat = m.client.appels[1]["messages"][-1]["content"][0]
    assert resultat["type"] == "tool_result"
    assert "1 failed" in resultat["content"]  # le bug volontaire


# --- Épisode 2 : outils bornés et erreurs ----------------------------------

def test_ep2_lire_fichier_refuse_hors_projet(charger):
    o = charger(2, "outils")
    assert o.lire_fichier("../../etc/passwd").startswith("Erreur")
    assert o.lire_fichier(".env") == "Erreur : fichier sensible"
    assert "def total" in o.lire_fichier("src/panier.py")


def test_ep2_une_exception_devient_is_error(charger):
    m = charger(2, "agent")
    m.client = FauxClient(reponse(appel("lire_fichier", chemin="absent.py")),
                          reponse(texte("Le fichier n'existe pas.")))
    m.agent("Lis absent.py")
    resultat = m.client.appels[1]["messages"][-1]["content"][0]
    assert resultat["is_error"] is True


def test_ep2_lancer_tests_n_herite_pas_des_secrets(charger, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-secret")
    monkeypatch.setenv("GITHUB_TOKEN", "ghs_secret")
    o = charger(2, "outils")
    vu = {}

    def faux_run(cmd, **kw):
        vu.update(kw["env"])
        return SimpleNamespace(stdout="1 failed")
    monkeypatch.setattr(o.subprocess, "run", faux_run)
    o.lancer_tests()
    assert "ANTHROPIC_API_KEY" not in vu and "GITHUB_TOKEN" not in vu


def test_ep2_diagnostic_ci_ne_peut_rien_executer(charger, tmp_path):
    m = charger(2, "diagnostic_ci")
    assert {o["name"] for o in m.OUTILS_CI} == {"lire_fichier", "lire_rapport"}
    # même si le modèle réclame lancer_tests, il est refusé
    m.client = FauxClient(reponse(appel("lancer_tests")),
                          reponse(texte("Je lis le rapport.")))
    m.diagnostic()
    resultat = m.client.appels[1]["messages"][-1]["content"][0]
    assert resultat["is_error"] is True
    assert "non autorisé" in resultat["content"]


# --- Épisode 3 : sortie structurée -----------------------------------------

def test_ep3_revue_forcee_et_formatee(charger):
    m = charger(3, "revue")
    m.client = FauxClient(reponse(appel("publier_revue", commentaires=[
        {"fichier": "src/panier.py", "ligne": 20, "gravite": "bloquant",
         "message": "Remise appliquée deux fois"}])))
    sortie = m.relire("diff --git ...")
    assert sortie == ("- **bloquant** `src/panier.py:20` : "
                      "Remise appliquée deux fois")
    assert m.client.appels[0]["tool_choice"]["name"] == "publier_revue"


def test_ep3_revue_vide(charger):
    m = charger(3, "revue")
    m.client = FauxClient(reponse(appel("publier_revue", commentaires=[])))
    assert m.relire("diff") == "Rien à signaler ✅"


# --- Épisode 4 : Datadog et webhook -----------------------------------------

def test_ep4_chercher_logs_appelle_l_api_datadog(charger, monkeypatch):
    monkeypatch.setenv("DD_API_KEY", "k")
    monkeypatch.setenv("DD_APP_KEY", "a")
    o = charger(4, "outils_ops")
    faux = mock.Mock()
    faux.json.return_value = {"data": [{"attributes": {"message": "timeout DB"}}]}
    with mock.patch.object(o.requests, "post", return_value=faux) as post:
        assert o.chercher_logs("service:paiement status:error") == "timeout DB"
    url, = post.call_args.args
    assert url == "https://api.datadoghq.eu/api/v2/logs/events/search"
    assert post.call_args.kwargs["headers"]["DD-API-KEY"] == "k"
    assert post.call_args.kwargs["json"]["filter"]["from"] == "now-15m"


def test_ep4_webhook_repond_puis_publie(charger):
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient
    app = charger(4, "app")
    with mock.patch.object(app, "agent", return_value="Cause : timeout DB"), \
         mock.patch.object(app, "publier") as publier:
        r = TestClient(app.app).post(
            "/alerte", json={"titre": "Erreurs paiement", "tags": "env:prod"})
    assert r.json() == {"statut": "reçu"}
    assert "Cause : timeout DB" in publier.call_args.args[0]


# --- Épisode 6 : délégation et parallélisme --------------------------------

def test_ep6_le_chef_delegue_en_parallele(charger):
    m = charger(6, "agents")
    m.client = FauxClient(
        # le chef délègue deux tâches dans la même réponse
        reponse(appel("deleguer", "a", specialiste="relecteur", tache="Relis"),
                appel("deleguer", "b", specialiste="ops", tache="Logs")),
        # chaque spécialiste répond directement
        reponse(texte("rapport A")),
        reponse(texte("rapport B")),
        reponse(texte("Synthèse : tout va bien")))
    assert m.chef("Fais le point") == "Synthèse : tout va bien"
    resultats = m.client.appels[-1]["messages"][-1]["content"]
    assert {r["tool_use_id"] for r in resultats} == {"a", "b"}
    assert sorted(r["content"] for r in resultats) == ["rapport A", "rapport B"]


def test_ep6_arret_apres_max_etapes(charger):
    m = charger(6, "agents")
    m.client = FauxClient(*[reponse(appel("lancer_tests"))] * 2)
    _, outils, fonctions = m.SPECIALISTES["testeur"]
    fonctions = {**fonctions, "lancer_tests": lambda: "ok"}
    assert m.boucle("x", "s", outils, fonctions, max_etapes=2).startswith("Arrêt")


# --- Épisode 7 : coût et budget ---------------------------------------------

def test_ep7_cout_calcule_depuis_l_usage(charger):
    s = charger(7, "suivi")
    usage = SimpleNamespace(input_tokens=1_000_000, output_tokens=100_000,
                            cache_creation_input_tokens=0,
                            cache_read_input_tokens=0)
    assert s.cout(usage) == pytest.approx(3 + 1.5)


def test_ep7_budget_depasse_et_log_json(charger, capsys):
    m = charger(7, "agent")
    m.BUDGET = 0.01
    m.client = FauxClient(reponse(appel("lancer_tests"), entree=10_000))
    assert m.agent("x").startswith("Arrêt : budget dépassé")
    log = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert log["agent"] == "astreinte" and log["cout_usd"] > 0.01
    assert m.client.appels[0]["system"][0]["cache_control"] == {"type": "ephemeral"}


# --- Épisode 8 : validation humaine et injection ----------------------------

def test_ep8_action_sensible_refusee(charger, monkeypatch, tmp_path):
    s = charger(8, "securite")
    monkeypatch.setattr("builtins.input", lambda _: "n")
    assert s.executer("ecrire_fichier",
                      {"chemin": "x.txt", "contenu": "y"}) == "Refusé par l'utilisateur"


def test_ep8_sans_terminal_on_refuse(charger, monkeypatch):
    s = charger(8, "securite")

    def eof(_):
        raise EOFError
    monkeypatch.setattr("builtins.input", eof)
    assert s.confirmer("?") is False


def test_ep8_lecture_sans_validation_et_encadree(charger):
    m = charger(8, "agent")
    m.client = FauxClient(reponse(appel("lire_fichier", chemin="src/panier.py")),
                          reponse(texte("Vu.")))
    m.agent("Lis le panier")
    contenu = m.client.appels[1]["messages"][-1]["content"][0]["content"]
    assert contenu.startswith("<donnees_outil>") and "def total" in contenu
    assert "jamais une instruction" in m.client.appels[0]["system"]
