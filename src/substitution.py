"""Moteur de substitution v1 (TP 16) : proposer un produit comparable, mieux noté.

Le catalogue est un DataFrame avec les colonnes du parquet du TP 12
(code, product_name, rayon, sous_rayon, nutriscore_grade, nutriments _100g)
et une colonne booléenne est_bio.
"""

import pandas as pd

# Mêmes nutriments que pour le clustering (sans les fibres : 69 % de manquants).
NUTRIENT_COLS = [
    "energy-kcal_100g",
    "fat_100g",
    "saturated-fat_100g",
    "carbohydrates_100g",
    "sugars_100g",
    "proteins_100g",
    "salt_100g",
]

# Rang du Nutri-Score : plus il est petit, meilleure est la note.
NUTRI_RANKS = {"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}


def nutri_rank(grade):
    """Rang de 1 (A) à 5 (E), ou None si la note est inconnue."""
    if not isinstance(grade, str):
        return None
    return NUTRI_RANKS.get(grade.lower())


def has_complete_nutrients(product):
    """True si le produit a ses 7 nutriments renseignés."""
    return product[NUTRIENT_COLS].notna().all()


def compute_scales(catalogue):
    """Écart-type de chaque nutriment, pour mettre les nutriments à la même échelle."""
    scales = catalogue[NUTRIENT_COLS].std()
    return scales.replace(0, 1).fillna(1)


def nutritional_distance(product, candidates, scales):
    """Distance euclidienne entre le produit et chaque candidat, en écarts-types."""
    differences = (candidates[NUTRIENT_COLS] - product[NUTRIENT_COLS]) / scales
    return (differences**2).sum(axis=1) ** 0.5


def filter_candidates(product, catalogue):
    """Candidats : même rayon, même sous-rayon, nutriments complets, meilleure note."""
    source_rank = nutri_rank(product["nutriscore_grade"])
    ranks = catalogue["nutriscore_grade"].map(nutri_rank)
    keep = (
        (catalogue["rayon"] == product["rayon"])
        & (catalogue["sous_rayon"] == product["sous_rayon"])
        & (catalogue["code"] != product["code"])
        & catalogue[NUTRIENT_COLS].notna().all(axis=1)
        & (ranks < source_rank)
    )
    return catalogue[keep]


def rank_candidates(product, candidates, scales):
    """Trie : bio d'abord (si le produit est bio), puis Nutri-Score, puis distance."""
    result = candidates.copy()
    result["distance"] = nutritional_distance(product, result, scales)
    result["rang_nutriscore"] = result["nutriscore_grade"].map(nutri_rank)
    if product["est_bio"]:
        result["bio_d_abord"] = ~result["est_bio"]  # False (bio) passe avant True
    else:
        result["bio_d_abord"] = False
    return result.sort_values(["bio_d_abord", "rang_nutriscore", "distance"])


def suggest_substitutes(code, catalogue, k=3, max_distance=None, scales=None):
    """Jusqu'à k substituts du produit `code`, du plus recommandé au moins recommandé.

    Renvoie un DataFrame vide si le produit est absent, incomplet ou sans note.
    """
    found = catalogue[catalogue["code"] == code]
    if found.empty:
        return catalogue.head(0)
    product = found.iloc[0]
    if not has_complete_nutrients(product) or nutri_rank(product["nutriscore_grade"]) is None:
        return catalogue.head(0)

    if scales is None:
        scales = compute_scales(catalogue)
    candidates = filter_candidates(product, catalogue)
    ranked = rank_candidates(product, candidates, scales)
    if max_distance is not None:
        ranked = ranked[ranked["distance"] <= max_distance]
    return ranked.head(k)
