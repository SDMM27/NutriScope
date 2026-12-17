"""TP 20 : tests des métriques de retrieval (rang réciproque et MRR).

Lancement : python -m pytest tests/test_metriques.py -v
"""

import pytest

from src.eval.metriques import mrr, rang_reciproque


def test_rang_1_quand_la_source_est_premiere():
    assert rang_reciproque(["fiche:A"], ["fiche:A"]) == 1.0


def test_rang_3_vaut_un_tiers():
    assert rang_reciproque(["fiche:A", "fiche:B"], ["x", "y", "fiche:A", "fiche:B"]) == pytest.approx(1 / 3)


def test_la_premiere_source_trouvee_gagne():
    # fiche:B est au rang 1, fiche:A au rang 3 : on prend le rang 1
    assert rang_reciproque(["fiche:A", "fiche:B"], ["fiche:B", "x", "fiche:A"]) == 1.0


def test_aucune_source_trouvee_vaut_0():
    assert rang_reciproque(["fiche:A"], ["x", "y"]) == 0.0


def test_attendus_vide_vaut_0():
    assert rang_reciproque([], ["fiche:A"]) == 0.0


def test_mrr_est_la_moyenne_des_rangs_reciproques():
    questions = [
        (["f:A"], ["f:A"]),                  # rang 1  -> 1.0
        (["f:A", "f:B"], ["x", "y", "f:A"]),  # rang 3  -> 1/3
        (["f:A"], ["x"]),                    # rien    -> 0.0
    ]
    assert mrr(questions) == pytest.approx((1 + 1 / 3 + 0) / 3)


def test_mrr_liste_vide_vaut_0():
    assert mrr([]) == 0.0
