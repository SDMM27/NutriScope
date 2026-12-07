"""Tests de l'appli Streamlit (TP 24), sans lancer l'API : requests.request est remplacé par une fausse API."""

import pytest
import requests
from streamlit.testing.v1 import AppTest

FICHIER_APP = "src/app/app.py"

NUTELLA = {
    "code": "3017620422003",
    "name": "Nutella",
    "brand": "Ferrero",
    "nutriscore_grade": "e",
    "nutriscore_score": 26,
    "completeness": 0.9,
    "categories": [],
    "nutrients": {
        "energy_kcal": 539.0,
        "proteins": 6.3,
        "carbohydrates": 57.5,
        "sugars": 56.3,
        "fat": 30.9,
        "saturated_fat": 10.6,
        "fiber": None,
        "salt": 0.107,
    },
}


class FausseReponse:
    def __init__(self, status_code, donnees=None):
        self.status_code = status_code
        self.donnees = donnees

    def json(self):
        return self.donnees


def brancher_fausse_api(monkeypatch, routes):
    """routes : dictionnaire {fin de l'URL: FausseReponse}. Renvoie la liste des URL appelées."""
    appels = []

    def fausse_requete(methode, url, **options):
        appels.append(url)
        for fin, reponse in routes.items():
            if url.endswith(fin):
                return reponse
        return FausseReponse(404)

    monkeypatch.setattr(requests, "request", fausse_requete)
    return appels


def chercher_code(code):
    app = AppTest.from_file(FICHIER_APP).run()
    app.text_input[0].input(code)
    app.button[0].click().run()
    return app


def textes(app):
    return " ".join(str(element.value) for element in app.markdown) + " ".join(
        str(element.value) for element in [*app.error, *app.warning, *app.info, *app.subheader]
    )


def test_fiche_produit_complete(monkeypatch):
    brancher_fausse_api(
        monkeypatch,
        {
            "/produits/3017620422003": FausseReponse(200, NUTELLA),
            "/score": FausseReponse(
                200, {"code": NUTELLA["code"], "predicted_grade": "e", "confidence": 0.87, "nutriscore_grade": "e"}
            ),
            "/substituts": FausseReponse(
                200,
                {
                    "code": NUTELLA["code"],
                    "nutriscore_grade": "e",
                    "substitutes": [
                        {
                            "code": "3045320094084",
                            "name": "Pâte noisettes",
                            "brand": "Bonne Maman",
                            "nutriscore_grade": "d",
                        },
                    ],
                },
            ),
        },
    )
    app = chercher_code("3017620422003")
    assert not app.exception
    assert "Nutella" in textes(app)
    assert "Pâte noisettes" in textes(app)


def test_produit_introuvable(monkeypatch):
    brancher_fausse_api(monkeypatch, {})
    app = chercher_code("1234567890123")
    assert "Produit introuvable" in textes(app)


def test_api_eteinte(monkeypatch):
    def api_eteinte(methode, url, **options):
        raise requests.ConnectionError

    monkeypatch.setattr(requests, "request", api_eteinte)
    app = chercher_code("3017620422003")
    assert "Impossible de joindre l'API" in textes(app)


def test_route_pas_encore_disponible(monkeypatch):
    brancher_fausse_api(monkeypatch, {"/produits/3017620422003": FausseReponse(501)})
    app = chercher_code("3017620422003")
    assert "pas encore disponible" in textes(app)


@pytest.mark.parametrize("saisie", ["abc", "123"])
def test_code_invalide_sans_appel_api(monkeypatch, saisie):
    appels = brancher_fausse_api(monkeypatch, {})
    app = chercher_code(saisie)
    assert "8 à 14 chiffres" in textes(app)
    assert appels == []


def test_assistant_repond(monkeypatch):
    brancher_fausse_api(
        monkeypatch,
        {
            "/assistant": FausseReponse(
                200, {"answer": "Oui : 56,3 g de sucres pour 100 g.", "sources": ["3017620422003"], "model": "qwen3:8b"}
            )
        },
    )
    app = AppTest.from_file(FICHIER_APP).run()
    app.chat_input[0].set_value("Le Nutella est-il sucré ?").run()
    assert "56,3 g de sucres" in textes(app)


def test_assistant_trop_lent(monkeypatch):
    def assistant_lent(methode, url, **options):
        raise requests.Timeout

    monkeypatch.setattr(requests, "request", assistant_lent)
    app = AppTest.from_file(FICHIER_APP).run()
    app.chat_input[0].set_value("Le Nutella est-il sucré ?").run()
    assert "n'a pas répondu" in textes(app)
