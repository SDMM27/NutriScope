"""API NutriScope (TP 23).

Pour l'instant, les 4 routes renvoient 501 : seul le contrat est fixé.
Chaque binôme remplace le `raise HTTPException(501, ...)` de ses routes par le vrai code.

Lancer : uvicorn src.api.main:app --reload   puis ouvrir http://127.0.0.1:8000/docs
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Path, Query

from src.api.schemas import AssistantAnswer, AssistantQuestion, Product, Score, Substitutes
from src.assistant.catalogue import _valeur, charger_catalogue

catalogue = None


def _nutriment(v):
    """Valeur d'une case du catalogue : None si vide, sinon arrondie à 2 décimales."""
    v = _valeur(v)
    if v is None:
        return None
    return round(float(v), 2)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global catalogue
    catalogue = charger_catalogue()
    yield

app = FastAPI(
    lifespan=lifespan,
    title="API NutriScope",
    description="Fiche produit, Nutri-Score prédit, substituts plus sains et assistant.",
    version="0.1.0",
)

# Un code-barres = 8 à 14 chiffres. Sinon FastAPI renvoie 422 tout seul.
CODE = Path(pattern=r"^\d{8,14}$", description="Code-barres du produit", examples=["3017620422003"])

# Codes d'erreur communs, affichés dans Swagger.
ERREUR_404 = {404: {"description": "Produit inconnu"}}
ERREUR_501 = {501: {"description": "Fonctionnalité pas encore disponible"}}
ERREUR_503 = {503: {"description": "Assistant indisponible"}}

@app.get("/produits/{code}", response_model=Product, responses={**ERREUR_404})
def lire_produit(code: str = CODE):
    produit = catalogue[catalogue["code"] == code]
    if produit.empty:
        raise HTTPException(status_code=404, detail=f"Produit {code} inconnu")
    ligne = produit.iloc[0]
    return {
        "code": ligne["code"],
        "name": _valeur(ligne["name"]),
        "brand": _valeur(ligne["brand_name"]),
        "nutriscore_grade": _valeur(ligne["nutriscore_grade"]),
        "nutriscore_score": _valeur(ligne["nutriscore_score"]),
        "completeness": _valeur(ligne["completeness"]),
        "categories": ligne["food_groups_tags"] if ligne["food_groups_tags"] is not None else [],
        "nutrients": {
            "energy_kcal": _nutriment(ligne["energy_kcal"]),
            "proteins": _nutriment(ligne["proteins"]),
            "carbohydrates": _nutriment(ligne["carbohydrates"]),
            "sugars": _nutriment(ligne["sugars"]),
            "fat": _nutriment(ligne["fat"]),
            "saturated_fat": _nutriment(ligne["saturated_fat"]),
            "fiber": _nutriment(ligne["fiber"]),
            "salt": _nutriment(ligne["salt"]),
        },
    }


@app.get("/produits/{code}/score", response_model=Score, responses={**ERREUR_404, **ERREUR_501})
def lire_score(code: str = CODE):
    raise HTTPException(status_code=501, detail="Score pas encore disponible")


@app.get("/produits/{code}/substituts", response_model=Substitutes, responses={**ERREUR_404, **ERREUR_501})
def lire_substituts(code: str = CODE, limit: int = Query(default=5, ge=1, le=20)):
    raise HTTPException(status_code=501, detail="Substituts pas encore disponibles")


@app.post("/assistant", response_model=AssistantAnswer, responses={**ERREUR_501, **ERREUR_503})
def demander_assistant(question: AssistantQuestion):
    raise HTTPException(status_code=501, detail="Assistant pas encore branché sur l'API")
