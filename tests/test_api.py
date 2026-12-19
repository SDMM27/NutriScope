import pandas as pd
import pytest
from fastapi.testclient import TestClient

from src.api import main

NUTELLA = "3017620422003"
PRODUIT_A_TROUS = "0001146901886"


@pytest.fixture
def client(monkeypatch):
    # Faux catalogue de 2 produits, avec les mêmes colonnes que celles lues par la route.
    faux_catalogue = pd.DataFrame([
        {
            "code": NUTELLA,
            "name": "Nutella",
            "brand_name": "Ferrero",
            "nutriscore_grade": "e",
            "nutriscore_score": 26,
            "completeness": 0.9,
            "food_groups_tags": ["en:sugary-snacks", "en:sweets"],
            "energy_kcal": 539,
            "proteins": 6.3,
            "carbohydrates": 57.5,
            "sugars": 56.3,
            "fat": 30.9,
            "saturated_fat": 10.6,
            "fiber": 2.8,
            "salt": 0.107,
        },
        {
            "code": PRODUIT_A_TROUS,
            "name": None,
            "brand_name": None,
            "nutriscore_grade": None,
            "nutriscore_score": None,
            "completeness": 0.1,
            "food_groups_tags": None,
            "energy_kcal": None,
            "proteins": None,
            "carbohydrates": None,
            "sugars": None,
            "fat": None,
            "saturated_fat": None,
            "fiber": None,
            "salt": None,
        },
    ])
    monkeypatch.setattr(main, "catalogue", faux_catalogue)
    return TestClient(main.app)


def test_sante(client, monkeypatch):
    monkeypatch.delenv("NUTRISCOPE_VERSION", raising=False)
    reponse = client.get("/sante")
    assert reponse.status_code == 200
    assert reponse.json() == {"statut": "ok", "version": main.app.version}

    monkeypatch.setenv("NUTRISCOPE_VERSION", "v1.2.3")
    reponse = client.get("/sante")
    assert reponse.status_code == 200
    assert reponse.json() == {"statut": "ok", "version": "v1.2.3"}


def test_produit_connu(client):
    response = client.get(f"/produits/{NUTELLA}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Nutella"
    assert data["categories"] == ["en:sugary-snacks", "en:sweets"]
    assert data["nutrients"]["salt"] == 0.11


def test_produit_a_trous(client):
    response = client.get(f"/produits/{PRODUIT_A_TROUS}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] is None
    assert data["categories"] == []
    assert data["nutrients"]["sugars"] is None


@pytest.mark.parametrize("avec_categories", [False, True])
def test_produit_charge_depuis_parquet(tmp_path, monkeypatch, avec_categories):
    produit = {
        "code": NUTELLA,
        "name": "Nutella",
        "brand_name": "Ferrero",
        "nutriscore_grade": "e",
        "nutriscore_score": 26,
        "completeness": 0.9,
    }
    categories = ["en:sugary-snacks", "en:sweets"]
    if avec_categories:
        produit["food_groups_tags"] = categories
    pd.DataFrame([produit]).to_parquet(tmp_path / "products.parquet", index=False)
    nutriments = dict.fromkeys(
        ("energy_kcal", "proteins", "carbohydrates", "sugars", "fat", "saturated_fat", "fiber", "salt"),
        1.0,
    )
    pd.DataFrame([{"code": NUTELLA, **nutriments}]).to_parquet(tmp_path / "nutrients.parquet", index=False)
    monkeypatch.setattr(main, "catalogue", main.charger_catalogue(tmp_path))

    response = TestClient(main.app).get(f"/produits/{NUTELLA}")

    assert response.status_code == 200
    assert response.json()["categories"] == (categories if avec_categories else [])


def test_produit_inconnu(client):
    response = client.get("/produits/00000000")
    assert response.status_code == 404


def test_code_invalide(client):
    response = client.get("/produits/abc")
    assert response.status_code == 422


# ---------- POST /assistant ----------
# Les tests n'appellent jamais le vrai Ollama : on le remplace par un faux client.


class FauxClient:
    """Renvoie, à chaque appel de discuter(), le message suivant de la liste préparée."""

    modele = "faux-modele"

    def __init__(self, messages_prepares):
        self.messages_prepares = list(messages_prepares)

    def discuter(self, messages, outils):
        return self.messages_prepares.pop(0)


class ClientEnPanne:
    """Simule Ollama arrêté : discuter() lève la même erreur que ClientOllama."""

    modele = "faux-modele"

    def discuter(self, messages, outils):
        raise ConnectionError("Ollama injoignable")


# 1er tour : le modèle demande l'outil chercher_produit ; 2e tour : il répond.
SCENARIO_NUTELLA = [
    {"tool_calls": [{"function": {"name": "chercher_produit", "arguments": {"code": NUTELLA}}}]},
    {"content": "Le Nutella contient 56,3 g de sucres pour 100 g."},
]


def test_assistant_repond(client, monkeypatch):
    monkeypatch.setattr(main, "ollama_client", FauxClient(SCENARIO_NUTELLA))
    response = client.post("/assistant", json={"question": "Le Nutella est-il sucré ?"})
    assert response.status_code == 200
    data = response.json()
    assert data["answer"] == "Le Nutella contient 56,3 g de sucres pour 100 g."
    assert data["model"] == "faux-modele"


def test_assistant_donne_ses_sources(client, monkeypatch):
    monkeypatch.setattr(main, "ollama_client", FauxClient(SCENARIO_NUTELLA))
    response = client.post("/assistant", json={"question": "Le Nutella est-il sucré ?"})
    assert response.json()["sources"] == [f"fiche produit {NUTELLA}"]


def test_assistant_indisponible(client, monkeypatch):
    monkeypatch.setattr(main, "ollama_client", ClientEnPanne())
    response = client.post("/assistant", json={"question": "Le Nutella est-il sucré ?"})
    assert response.status_code == 503


def test_assistant_question_vide(client):
    response = client.post("/assistant", json={"question": ""})
    assert response.status_code == 422
