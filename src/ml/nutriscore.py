"""Chargement et inférence du pipeline de classification Nutri-Score du TP 14."""

from decimal import Decimal
from pathlib import Path

import joblib
from sklearn.pipeline import Pipeline

from src.ml.pretraitement import FEATURES, preparer_entree_produit


def _verifier_pipeline(modele: object) -> None:
    if not isinstance(modele, Pipeline):
        raise TypeError("L'artefact Nutri-Score doit contenir un pipeline scikit-learn.")

    etapes_attendues = ["variables_derivees", "preprocessor", "model"]
    etapes = list(modele.named_steps)
    if etapes != etapes_attendues:
        raise ValueError(f"Ordre/étapes incorrects : {etapes}. Ordre attendu : {etapes_attendues}")


def charger_modele(chemin: Path) -> Pipeline:
    """Charge un pipeline scikit-learn exporté depuis un entraînement de confiance.

    Le chemin est fourni par l'appelant. Le format joblib peut exécuter du code
    au chargement, donc réserver cette fonction aux artefacts produits par le projet.
    """
    modele = joblib.load(chemin)
    _verifier_pipeline(modele)
    return modele


def predire_nutriscore(
    modele: Pipeline,
    nutriments_bdd: dict[str, Decimal | float | None],
) -> tuple[str, float]:
    """Renvoie le grade prédit et la probabilité associée à ce grade.

    Le pipeline est déjà entraîné et chargé. Les clés des nutriments sont les
    noms des colonnes SQL. Le grade et la confiance alimenteront les champs
    `predicted_grade` et `confidence` de la réponse du TP 23.
    """

    _verifier_pipeline(modele)
    entree = preparer_entree_produit(nutriments_bdd)
    assert entree.shape == (1, len(FEATURES))

    predictions = modele.predict(entree)
    probabilites = modele.predict_proba(entree)

    grade = str(predictions[0])
    indice = list(modele.classes_).index(grade)
    confiance = float(probabilites[0, indice])

    return grade, confiance
