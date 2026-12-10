from decimal import Decimal

import pandas as pd
import pytest

from src.ml.pretraitement import ajouter_ecart_energie, preparer_entree_produit

COLONNES_ATTENDUES = [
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
    "pnns_groups_1",
    "pnns_groups_2",
]
ECART_ENERGIE = "ecart_energie_kcal_100g"


@pytest.fixture
def produit_energie():
    return pd.DataFrame(
        {"energy-kcal_100g": [130], "proteins_100g": [8], "carbohydrates_100g": [10], "fat_100g": [5]},
        index=[42],
    )


def test_ajouter_ecart_energie_calcule_sans_modifier_entree(produit_energie):
    avant = produit_energie.copy(deep=True)

    resultat = ajouter_ecart_energie(produit_energie)

    assert resultat.loc[42, ECART_ENERGIE] == 13  # 130 - (4 × 8 + 4 × 10 + 9 × 5)
    pd.testing.assert_frame_equal(produit_energie, avant)
    pd.testing.assert_frame_equal(resultat.drop(columns=ECART_ENERGIE), avant)


@pytest.mark.parametrize("colonne", ["energy-kcal_100g", "proteins_100g", "carbohydrates_100g", "fat_100g"])
@pytest.mark.parametrize("valeur", [None, float("nan"), "inconnue"], ids=["none", "nan", "non-convertible"])
def test_ajouter_ecart_energie_propage_une_valeur_indisponible(produit_energie, colonne, valeur):
    produit_energie[colonne] = [valeur]

    assert pd.isna(ajouter_ecart_energie(produit_energie).loc[42, ECART_ENERGIE])


def test_ajouter_ecart_energie_accepte_les_chaines_numeriques():
    entree = pd.DataFrame(
        {"energy-kcal_100g": ["115.5"], "proteins_100g": ["8.5"], "carbohydrates_100g": ["10"], "fat_100g": ["5"]}
    )

    assert ajouter_ecart_energie(entree).loc[0, ECART_ENERGIE] == pytest.approx(-3.5)


def test_ajouter_ecart_energie_conserve_les_zeros(produit_energie):
    produit_energie.loc[42] = 0

    resultat = ajouter_ecart_energie(produit_energie)

    assert resultat.loc[42, ECART_ENERGIE] == 0
    pd.testing.assert_frame_equal(resultat.drop(columns=ECART_ENERGIE), produit_energie)


def test_preparer_entree_produit_respecte_le_contrat_et_convertit_les_decimaux():
    nutriments = {
        "energy_kcal": Decimal("130.25"),
        "fat": Decimal("5.50"),
        "saturated_fat": Decimal("1.75"),
        "carbohydrates": Decimal("10.25"),
        "sugars": Decimal("4.50"),
        "proteins": Decimal("8.75"),
        "salt": Decimal("0.25"),
        "fiber": Decimal("2.50"),
    }

    resultat = preparer_entree_produit(nutriments)

    assert resultat.shape == (1, 13)
    assert resultat.columns.tolist() == COLONNES_ATTENDUES
    colonnes_nutriments = COLONNES_ATTENDUES[:8]
    assert resultat.loc[0, colonnes_nutriments].tolist() == [130.25, 5.5, 1.75, 10.25, 4.5, 8.75, 0.25, 2.5]
    assert all(pd.api.types.is_float_dtype(resultat[colonne]) for colonne in colonnes_nutriments)
    assert resultat.loc[0, COLONNES_ATTENDUES[8:]].isna().all()


def test_preparer_entree_produit_preserve_valeurs_manquantes_et_zeros():
    resultat = preparer_entree_produit(
        {"energy_kcal": 0.0, "fiber": Decimal("0.00"), "fat": None, "proteins": float("nan")}
    )

    colonnes_zero = ["energy-kcal_100g", "fiber_100g"]
    assert resultat.loc[0, colonnes_zero].tolist() == [0.0, 0.0]
    assert resultat.drop(columns=colonnes_zero).isna().all().all()
    assert pd.api.types.is_object_dtype(resultat["pnns_groups_1"])
    assert pd.api.types.is_object_dtype(resultat["pnns_groups_2"])


def test_preparer_entree_produit_ignore_la_cible_et_les_colonnes_hors_contrat():
    nutriments = {"energy_kcal": 130.0}
    resultat = preparer_entree_produit(
        {**nutriments, "nutriscore_grade": "a", "nutriscore_score": -4, "energy": 544.0, "code": "123"}
    )

    pd.testing.assert_frame_equal(resultat, preparer_entree_produit(nutriments))
