"""Vérifie le contrat HTTP de la route de prédiction du Nutri-Score."""

from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from src.api import main
from src.ml.pretraitement import COLONNES_BDD_VERS_MODELE

CODE_TEST = "0123456789012"


@pytest.fixture
def modele(monkeypatch):
    modele_test = object()
    chargements = []

    def charger(chemin):
        chargements.append(chemin)
        return modele_test

    monkeypatch.setattr(main, "charger_modele", charger)
    return modele_test, chargements


@pytest.fixture
def client(modele, monkeypatch):
    monkeypatch.setattr(main, "charger_catalogue", lambda: None)
    monkeypatch.setattr(main.ollama_client, "prechauffer", lambda: None)
    with TestClient(main.app) as client_api:
        yield client_api


@pytest.mark.parametrize("code", ["1234567", "123456789012345", "1234567a"])
def test_score_refuse_un_code_invalide(client, code):
    reponse = client.get(f"/produits/{code}/score")

    assert reponse.status_code == 422
    erreurs = reponse.json()["detail"]
    assert any(erreur["loc"] == ["path", "code"] for erreur in erreurs)


@pytest.mark.parametrize("grade_enregistre", ["c", None])
def test_score_conserve_le_code_et_distingue_les_grades(client, monkeypatch, modele, grade_enregistre):
    modele_test, chargements = modele
    nutriments = dict.fromkeys(COLONNES_BDD_VERS_MODELE)
    nutriments["fiber"] = Decimal("0.00")

    def lire(code):
        assert code == CODE_TEST
        return {**nutriments, "nutriscore_grade": grade_enregistre}

    def predire(modele_recu, entree):
        assert modele_recu is modele_test
        assert entree == nutriments
        return "b", 0.75

    monkeypatch.setattr(main, "lire_produit_par_code", lire)
    monkeypatch.setattr(main, "predire_nutriscore", predire)

    for _ in range(2):
        reponse = client.get(f"/produits/{CODE_TEST}/score")
        assert reponse.status_code == 200
        assert reponse.json() == {
            "code": CODE_TEST,
            "predicted_grade": "b",
            "confidence": 0.75,
            "nutriscore_grade": grade_enregistre,
        }

    assert chargements == [main.MODELE_NUTRISCORE]


@pytest.mark.parametrize(
    ("produit", "detail"),
    [
        (None, f"Produit {CODE_TEST} inconnu"),
        # Le LEFT JOIN produit des NULL pour chaque nutriment si la ligne manque.
        (
            {**dict.fromkeys(COLONNES_BDD_VERS_MODELE), "nutriscore_grade": "c"},
            f"Produit {CODE_TEST} sans données nutritionnelles exploitables",
        ),
    ],
)
def test_score_renvoie_404_sans_prediction(client, monkeypatch, produit, detail):
    def predire(*args):
        pytest.fail("La prédiction ne doit pas être appelée")

    monkeypatch.setattr(main, "lire_produit_par_code", lambda code: produit)
    monkeypatch.setattr(main, "predire_nutriscore", predire)

    reponse = client.get(f"/produits/{CODE_TEST}/score")

    assert reponse.status_code == 404
    assert reponse.json() == {"detail": detail}


def test_score_documente_les_statuts_http(client):
    operation = client.get("/openapi.json").json()["paths"]["/produits/{code}/score"]["get"]

    assert set(operation["responses"]) == {"200", "404", "422", "503"}


def test_score_renvoie_503_sans_modele(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "MODELE_NUTRISCORE", tmp_path / "model.joblib")
    monkeypatch.setattr(main, "charger_catalogue", lambda: None)
    monkeypatch.setattr(main.ollama_client, "prechauffer", lambda: None)

    def lire(code):
        pytest.fail("La base ne doit pas être appelée sans modèle")

    monkeypatch.setattr(main, "lire_produit_par_code", lire)
    with TestClient(main.app) as client_api:
        reponse = client_api.get(f"/produits/{CODE_TEST}/score")

    assert reponse.status_code == 503
    assert reponse.json() == {"detail": "Modèle de prédiction du Nutri-Score indisponible"}
