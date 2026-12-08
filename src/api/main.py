"""API FastAPI NutriScope : fiches, prédiction du Nutri-Score et assistant."""

import math
from contextlib import asynccontextmanager
from decimal import Decimal
from pathlib import Path as FilePath

from fastapi import FastAPI, HTTPException, Path, Query, Request

from src.api.schemas import AssistantAnswer, AssistantQuestion, Nutrients, Product, Score, Substitutes
from src.assistant.assistant import repondre
from src.assistant.catalogue import charger_catalogue
from src.assistant.client_ollama import ClientOllama
from src.database.connection import lire_fiche_produit_par_code, lire_produit_par_code
from src.ml.nutriscore import charger_modele, predire_nutriscore
from src.ml.pretraitement import COLONNES_BDD_VERS_MODELE

ROOT = FilePath(__file__).resolve().parents[2]
MODELE_NUTRISCORE = ROOT / "models" / "model.joblib"

# Valeurs de repli utiles aux tests unitaires lancés sans le lifespan FastAPI.
catalogue = None
ollama_client = ClientOllama(timeout=60)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Charge les ressources disponibles sans bloquer les routes indépendantes."""
    try:
        app.state.catalogue = charger_catalogue(ROOT / "data" / "extracts")
    except FileNotFoundError:
        app.state.catalogue = None

    try:
        app.state.modele_nutriscore = charger_modele(MODELE_NUTRISCORE)
    except FileNotFoundError:
        app.state.modele_nutriscore = None

    app.state.ollama_client = ollama_client
    yield


app = FastAPI(
    lifespan=lifespan,
    title="API NutriScope",
    description="Fiche produit, Nutri-Score prédit, substituts et assistant.",
    version="0.1.0",
)

CODE = Path(pattern=r"^\d{8,14}$", description="Code-barres du produit", examples=["3017620422003"])
ERREUR_404 = {404: {"description": "Produit inconnu"}}
ERREUR_501 = {501: {"description": "Fonctionnalité pas encore disponible"}}
ERREUR_503 = {503: {"description": "Ressource nécessaire indisponible"}}


_NUMERIQUE_FICHE = (
    "energy_kcal",
    "proteins",
    "carbohydrates",
    "sugars",
    "fat",
    "saturated_fat",
    "fiber",
    "salt",
)


def _valeur_ou_none(valeur):
    """Convertit les marqueurs NaN issus d'un DataFrame en valeur absente."""
    if valeur is None:
        return None
    try:
        if math.isnan(valeur):
            return None
    except (TypeError, ValueError):
        pass
    return valeur


def _en_float_ou_none(valeur: Decimal | float | None) -> float | None:
    """Convertit un nombre SQL sans transformer une valeur manquante en zéro."""
    valeur = _valeur_ou_none(valeur)
    return None if valeur is None else round(float(valeur), 2)


@app.get("/produits/{code}", response_model=Product, responses={**ERREUR_404})
def lire_produit(code: str = CODE):
    produit = lire_fiche_produit_par_code(code)
    if produit is None:
        raise HTTPException(status_code=404, detail=f"Produit {code} inconnu")

    nutriments = {nom: _en_float_ou_none(produit.get(nom)) for nom in _NUMERIQUE_FICHE}
    return Product(
        code=code,
        name=_valeur_ou_none(produit.get("name")),
        brand=_valeur_ou_none(produit.get("brand")),
        nutriscore_grade=_valeur_ou_none(produit.get("nutriscore_grade")),
        nutriscore_score=_valeur_ou_none(produit.get("nutriscore_score")),
        completeness=_en_float_ou_none(produit.get("completeness")),
        categories=_valeur_ou_none(produit.get("categories")) or [],
        nutrients=Nutrients(**nutriments),
    )


@app.get(
    "/produits/{code}/score",
    response_model=Score,
    responses={
        **ERREUR_404,
        503: {"description": "Artefact du modèle Nutri-Score absent"},
    },
)
def lire_score(request: Request, code: str = CODE):
    modele = getattr(request.app.state, "modele_nutriscore", None)
    if modele is None:
        raise HTTPException(status_code=503, detail="Modèle de prédiction du Nutri-Score indisponible")

    produit = lire_produit_par_code(code)
    if produit is None:
        raise HTTPException(status_code=404, detail=f"Produit {code} inconnu")

    nutriments = {colonne: produit[colonne] for colonne in COLONNES_BDD_VERS_MODELE}
    if all(valeur is None for valeur in nutriments.values()):
        raise HTTPException(status_code=404, detail=f"Produit {code} sans données nutritionnelles exploitables")

    grade, confiance = predire_nutriscore(modele, nutriments)
    return Score(
        code=code,
        predicted_grade=grade,
        confidence=confiance,
        nutriscore_grade=produit["nutriscore_grade"],
    )


@app.get("/produits/{code}/substituts", response_model=Substitutes, responses={**ERREUR_404, **ERREUR_501})
def lire_substituts(code: str = CODE, limit: int = Query(default=5, ge=1, le=20)):
    raise HTTPException(status_code=501, detail="Substituts pas encore disponibles")


@app.post(
    "/assistant",
    response_model=AssistantAnswer,
    responses={422: {"description": "Question invalide"}, 503: {"description": "Assistant indisponible"}},
)
def demander_assistant(request: Request, question: AssistantQuestion):
    catalogue_actif = getattr(request.app.state, "catalogue", catalogue)
    client_actif = getattr(request.app.state, "ollama_client", ollama_client)
    if catalogue_actif is None:
        raise HTTPException(status_code=503, detail="Catalogue produit indisponible")

    try:
        resultat = repondre(question.question, catalogue_actif, client_actif)
    except (ConnectionError, RuntimeError) as erreur:
        raise HTTPException(status_code=503, detail="Assistant indisponible : réessayez plus tard.") from erreur

    sources = []
    for appel in resultat["appels"]:
        if appel.get("outil") == "chercher_produit":
            for produit in appel.get("resultat", {}).get("produits", []):
                code_produit = produit.get("code")
                if code_produit is not None:
                    source = f"fiche produit {code_produit}"
                    if source not in sources:
                        sources.append(source)

    return AssistantAnswer(answer=resultat["reponse"], sources=sources, model=client_actif.modele)
