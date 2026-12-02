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


def test_produit_inconnu(client):
    response = client.get("/produits/00000000")
    assert response.status_code == 404


def test_code_invalide(client):
    response = client.get("/produits/abc")
    assert response.status_code == 422
