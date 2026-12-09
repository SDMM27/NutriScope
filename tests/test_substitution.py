import pandas as pd

from src.substitution import NUTRIENT_COLS, compute_scales, nutri_rank, suggest_substitutes


def produit(code, note="d", **champs):
    """Un produit de test : tous les nutriments à 5 g, sauf ceux passés en paramètre."""
    ligne = {col: 5.0 for col in NUTRIENT_COLS}
    ligne.update(code=code, product_name=code, nutriscore_grade=note,
                 rayon="sugary-snacks", sous_rayon="biscuits", est_bio=False)
    ligne.update(champs)
    return ligne


def codes(resultat):
    return list(resultat["code"])


def test_nutri_rank():
    assert nutri_rank("a") == 1
    assert nutri_rank("E") == 5
    assert nutri_rank("unknown") is None
    assert nutri_rank(None) is None


def test_garde_meme_sous_rayon_mieux_note_et_complet():
    catalogue = pd.DataFrame([
        produit("source"),
        produit("ok", "c"),
        produit("autre-rayon", "a", rayon="beverages"),
        produit("autre-sous-rayon", "a", sous_rayon="cakes"),
        produit("incomplet", "a", **{"sugars_100g": None}),
        produit("meme-note", "d"),
        produit("note-inconnue", "unknown"),
    ])
    assert codes(suggest_substitutes("source", catalogue)) == ["ok"]


def test_fibres_manquantes_ne_bloquent_pas():
    catalogue = pd.DataFrame([produit("source"), produit("ok", "a")])
    catalogue["fiber_100g"] = None
    assert codes(suggest_substitutes("source", catalogue)) == ["ok"]


def test_bio_d_abord_puis_note_puis_distance():
    catalogue = pd.DataFrame([
        produit("source", est_bio=True),
        produit("non-bio-a", "a"),
        produit("bio-c", "c", est_bio=True),
        produit("bio-b-loin", "b", est_bio=True, **{"sugars_100g": 9.0}),
        produit("bio-b-proche", "b", est_bio=True, **{"sugars_100g": 6.0}),
    ])
    resultat = suggest_substitutes("source", catalogue, k=4)
    assert codes(resultat) == ["bio-b-proche", "bio-b-loin", "bio-c", "non-bio-a"]


def test_seuil_de_distance():
    catalogue = pd.DataFrame([produit("source"), produit("ok", "b", **{"sugars_100g": 6.0})])
    echelles = pd.Series(1.0, index=NUTRIENT_COLS)
    assert suggest_substitutes("source", catalogue, max_distance=0.9, scales=echelles).empty
    resultat = suggest_substitutes("source", catalogue, max_distance=1.0, scales=echelles)
    assert resultat["distance"].iloc[0] == 1.0


def test_produit_absent():
    catalogue = pd.DataFrame([produit("source")])
    assert suggest_substitutes("absent", catalogue).empty


def test_echelle_nulle_remplacee_par_1():
    catalogue = pd.DataFrame([produit("a"), produit("b")])
    assert (compute_scales(catalogue) == 1).all()
