"""Prétraitement des variables pour la prédiction du Nutri-Score (TP 14 / TP 23)."""

from collections.abc import Mapping
from decimal import Decimal

import pandas as pd

NUMERIC_FEATURES: list[str] = [
    "energy-kcal_100g",
    "fat_100g",
    "saturated-fat_100g",
    "carbohydrates_100g",
    "sugars_100g",
    "proteins_100g",
    "salt_100g",
    "fiber_100g",
    "fruits-vegetables-legumes_100g",
    "nova_group",
    "additives_n",
]

CATEGORICAL_FEATURES: list[str] = ["pnns_groups_1", "pnns_groups_2"]

FEATURES: list[str] = [*NUMERIC_FEATURES, *CATEGORICAL_FEATURES]

# Correspondance entre les colonnes de la table PostgreSQL `nutrients` et les noms attendus par le modèle TP 14.
COLONNES_BDD_VERS_MODELE: dict[str, str] = {
    "energy_kcal": "energy-kcal_100g",
    "fat": "fat_100g",
    "saturated_fat": "saturated-fat_100g",
    "carbohydrates": "carbohydrates_100g",
    "sugars": "sugars_100g",
    "proteins": "proteins_100g",
    "salt": "salt_100g",
    "fiber": "fiber_100g",
}


def ajouter_ecart_energie(X: pd.DataFrame) -> pd.DataFrame:
    """Calcule et ajoute la variable dérivée `ecart_energie_kcal_100g`."""

    # 1. Copier le DataFrame pour éviter toute modification de l'entrée
    X_copy = X.copy()

    # 2. Convertir les quatre colonnes nécessaires en valeurs numériques
    proteins_100g = pd.to_numeric(
        X_copy["proteins_100g"],
        errors="coerce",
    )
    carbohydrates_100g = pd.to_numeric(
        X_copy["carbohydrates_100g"],
        errors="coerce",
    )
    fat_100g = pd.to_numeric(
        X_copy["fat_100g"],
        errors="coerce",
    )
    energy_kcal_100g = pd.to_numeric(
        X_copy["energy-kcal_100g"],
        errors="coerce",
    )

    # 3. Calculer l'énergie estimée selon les coefficients d'Atwater
    atwater = 4 * proteins_100g + 4 * carbohydrates_100g + 9 * fat_100g

    # 4. Calculer l'écart entre l'énergie déclarée et l'énergie estimée
    X_copy["ecart_energie_kcal_100g"] = energy_kcal_100g - atwater

    # 5. Retourner la copie modifiée
    return X_copy


def preparer_entree_produit(nutriments_bdd: Mapping[str, Decimal | float | None]) -> pd.DataFrame:
    """Transforme une ligne de la table `nutrients` en entrée prête pour le modèle TP 14.

    Objectif :
        Faire le pont entre le schéma PostgreSQL (`sql/schema.sql`, noms courts sans `_100g`)
        et les 13 colonnes attendues par le pipeline entraîné sur l'export TP 14.
        Les 5 variables absentes de PostgreSQL (`fruits-vegetables-legumes_100g`,
        `nova_group`, `additives_n`, `pnns_groups_1`, `pnns_groups_2`) sont mises à `NaN`
        pour être prises en charge par le préprocesseur du pipeline.

    Args:
        nutriments_bdd: Dictionnaire associant les noms de colonnes SQL de la table
            `nutrients` (ex. `"energy_kcal"`, `"proteins"`, `"fat"`, ...) à leur valeur
            numérique ou `None` si la donnée manque en base.

    Returns:
        Un DataFrame d'une seule ligne contenant exactement les 13 colonnes de `FEATURES`
        dans le bon ordre.
    """

    ligne = {col: float("nan") for col in FEATURES}

    for col_bdd, col_modele in COLONNES_BDD_VERS_MODELE.items():
        valeur = nutriments_bdd.get(col_bdd)
        if valeur is not None and not pd.isna(valeur):
            ligne[col_modele] = float(valeur)

    df = pd.DataFrame([ligne], columns=FEATURES)
    # L'encodeur attend des colonnes de type objet, même quand toutes les
    # catégories sont manquantes.
    types = {**dict.fromkeys(NUMERIC_FEATURES, float), **dict.fromkeys(CATEGORICAL_FEATURES, object)}
    return df.astype(types)
