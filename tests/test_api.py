import pandas as pd
import pytest
from fastapi.testclient import TestClient

from src.api import main

NUTELLA = "3017620422003"
PRODUIT_A_TROUS = "0001146901886"


@pytest.fixture
def client(monkeypatch):
    # Catalogue factice de deux produits pour la fiche et assistant.
    faux_catalogue = pd.DataFrame(
        [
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
        ]
    )
    monkeypatch.setattr(main, "catalogue", faux_catalogue)

    def lire_fiche(code):
        lignes = faux_catalogue[faux_catalogue["code"] == code]
        if lignes.empty:
            return None
        ligne = lignes.iloc[0]
        return {
            "code": ligne["code"],
            "name": ligne["name"],
            "brand": ligne["brand_name"],
            "nutriscore_grade": ligne["nutriscore_grade"],
            "nutriscore_score": ligne["nutriscore_score"],
            "completeness": ligne["completeness"],
            "categories": ligne["food_groups_tags"],
            "energy_kcal": ligne["energy_kcal"],
            "proteins": ligne["proteins"],
            "carbohydrates": ligne["carbohydrates"],
            "sugars": ligne["sugars"],
            "fat": ligne["fat"],
            "saturated_fat": ligne["saturated_fat"],
            "fiber": ligne["fiber"],
            "salt": ligne["salt"],
        }

    monkeypatch.setattr(main, "lire_fiche_produit_par_code", lire_fiche)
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
