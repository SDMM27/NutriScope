from itertools import pairwise

import pytest

from src.rag.decoupage import decouper


def test_un_texte_court_reste_entier():
    texte = "Augmenter\n\nLes fruits et légumes\n\nLes légumes secs"

    extraits = decouper(texte)

    assert extraits == [texte]


def test_exemple_chiffre():
    assert decouper("ABCDEFGHIJ", taille_max=4, chevauchement=1) == ["ABCD", "DEFG", "GHIJ"]


def test_texte_vide_retourne_une_liste_vide():
    assert decouper("") == []


def test_chevauchement_conserve_le_contexte_autour_d_une_coupure():
    texte = "Les légumineuses se consomment au moins deux fois par semaine."
    extraits = decouper(texte, taille_max=20, chevauchement=5)
    assert all(len(e) <= 20 for e in extraits)
    for a, b in pairwise(extraits):
        assert a[-5:] == b[:5], "deux extraits consécutifs partagent le chevauchement"
    reconstruit = extraits[0] + "".join(e[5:] for e in extraits[1:])
    assert reconstruit == texte, "aucun caractère perdu ni dupliqué"


def test_parametres_invalides_levent_valueerror():
    for kwargs in ({"taille_max": 0}, {"taille_max": 4, "chevauchement": 4},
                   {"taille_max": 4, "chevauchement": -1}):
        with pytest.raises(ValueError):
            decouper("ABCDEFGHIJ", **kwargs)