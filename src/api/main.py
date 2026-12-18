"""API NutriScope (TP 23).

Routes branchées : GET /produits/{code}, GET /produits/{code}/score et POST /assistant.
Encore en 501 : GET /produits/{code}/substituts.

Lancer : uvicorn src.api.main:app --reload   puis ouvrir http://127.0.0.1:8000/docs
"""

import os
from contextlib import asynccontextmanager
from pathlib import Path as FilePath

from fastapi import FastAPI, HTTPException, Path, Query, Request

from src.api.schemas import AssistantAnswer, AssistantQuestion, Product, Score, Substitutes
from src.assistant.assistant import repondre
from src.assistant.catalogue import _valeur, charger_catalogue
from src.assistant.client_ollama import ClientOllama
from src.database.connection import lire_produit_par_code
from src.ml.nutriscore import charger_modele, predire_nutriscore
from src.ml.pretraitement import COLONNES_BDD_VERS_MODELE

MODELE_NUTRISCORE = FilePath(__file__).resolve().parents[2] / "models" / "model.joblib"

catalogue = None

# Délai par tour de modèle. Mesuré le 07/12 sur le poste de démo, modèle déjà en mémoire :
# 8,5 s puis 21,8 s pour la même question. 60 s laisse de la marge sans faire attendre indéfiniment.
ollama_client = ClientOllama(timeout=60)


def _nombre_arrondi(v):
    """Valeur d'une case du catalogue : None si vide, sinon arrondie à 2 décimales."""
    v = _valeur(v)
    if v is None:
        return None
    return round(float(v), 2)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global catalogue
    catalogue = charger_catalogue()
    # Charge le modèle dès le démarrage : sinon la 1re question attend le chargement (> 30 s) et finit en 503.
    # Si Ollama est arrêté, l'API démarre quand même : seules les routes produit marcheront.
    try:
        ollama_client.prechauffer()
    except OSError as e:
        print(f"Préchauffage d'Ollama impossible, l'assistant répondra 503 : {e}")
    try:
        app.state.modele_nutriscore = charger_modele(MODELE_NUTRISCORE)
    except FileNotFoundError:
        app.state.modele_nutriscore = None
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


@app.get("/sante", summary="Vérifier la disponibilité HTTP et la version de l’API")
def lire_sante() -> dict[str, str]:
    return {"statut": "ok", "version": os.getenv("NUTRISCOPE_VERSION", app.version)}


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
        "completeness": _nombre_arrondi(ligne["completeness"]),
        "categories": ligne["food_groups_tags"] if ligne["food_groups_tags"] is not None else [],
        "nutrients": {
            "energy_kcal": _nombre_arrondi(ligne["energy_kcal"]),
            "proteins": _nombre_arrondi(ligne["proteins"]),
            "carbohydrates": _nombre_arrondi(ligne["carbohydrates"]),
            "sugars": _nombre_arrondi(ligne["sugars"]),
            "fat": _nombre_arrondi(ligne["fat"]),
            "saturated_fat": _nombre_arrondi(ligne["saturated_fat"]),
            "fiber": _nombre_arrondi(ligne["fiber"]),
            "salt": _nombre_arrondi(ligne["salt"]),
        },
    }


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


@app.post("/assistant", response_model=AssistantAnswer, responses={**ERREUR_503})
def demander_assistant(question: AssistantQuestion):
    try:
        resultat = repondre(question.question, catalogue, ollama_client)
    except (ConnectionError, RuntimeError):
        # Ollama arrêté, trop lent (timeout) ou en erreur : panne d'un service externe, pas un bug.
        raise HTTPException(status_code=503, detail="Assistant indisponible : réessayez plus tard.")

    # Sources = fiches produit renvoyées par l'outil chercher_produit pendant la conversation.
    sources = []
    for appel in resultat["appels"]:
        if appel["outil"] == "chercher_produit":
            for produit in appel["resultat"].get("produits", []):
                sources.append(f"fiche produit {produit['code']}")
    return {"answer": resultat["reponse"], "sources": sources, "model": ollama_client.modele}
