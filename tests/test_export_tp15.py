"""Contrat d'export TP15, sans échantillon de données externe."""

import duckdb
import pytest

from src.storage.commun import sql_chemin
from src.storage.export_features import exporter


@pytest.mark.parametrize("valeur_attendue", [None, 25.0])
def test_export_tp15_avec_ou_sans_la_colonne_fruits_legumes(tmp_path, valeur_attendue):
    produits = tmp_path / "produits" / "rayon=beverages"
    produits.mkdir(parents=True)
    fichier = produits / "beverages.parquet"
    fruits = (
        ', 25.0::FLOAT AS "fruits-vegetables-legumes_100g"'
        if valeur_attendue is not None
        else ""
    )
    with duckdb.connect() as con:
        con.execute(f"""
            COPY (
                SELECT '0001' AS code, 'Produit synthétique' AS product_name,
                120.0 AS "energy-kcal_100g", 2.0 AS fat_100g, 1.0 AS "saturated-fat_100g",
                15.0 AS carbohydrates_100g, 4.0 AS sugars_100g, 3.0 AS proteins_100g,
                0.1 AS salt_100g, 2.0 AS fiber_100g, 0 AS additives_n,
                1 AS nova_group, 1 AS nutriscore_score, 'b' AS nutriscore_grade {fruits}
            ) TO '{sql_chemin(fichier)}' (FORMAT PARQUET)
        """)
        sortie = exporter(produits.parent, tmp_path / "exports", "20251014")
        lignes = con.read_parquet(str(sortie)).project('code, "fruits-vegetables-legumes_100g"').fetchall()
    assert lignes == [("0001", valeur_attendue)]
