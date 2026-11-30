"""TP 20, itération 1 : les fiches des codes-barres cités passent en tête (score 1.0)."""

import json

from src.rag import comparaison as C
from src.rag import indexer as I
from tests.faux_embeddings import FauxEmbeddings

FAUX = FauxEmbeddings()

FICHES_TEST = [
    ("1111111111111", "Pâte à tartiner", "Marque A", "Épicerie sucrée", "E"),
    ("2222222222222", "Barre chocolatée", "Marque B", "Biscuits", "D"),
    ("3333333333333", "Soda cola", "Marque C", "Boissons", "E"),
]


def _collection(tmp_path):
    dossier = tmp_path / "fiches"
    dossier.mkdir()
    with open(dossier / "metadonnees.jsonl", "w", encoding="utf-8") as meta:
        for code, nom, marque, rayon, ns in FICHES_TEST:
            (dossier / f"{code}.txt").write_text(
                f"Produit : {nom} — {marque}\nCode-barres : {code}\nRayon : {rayon}\n"
                f"Nutri-Score : {ns}\nSource : test\n", encoding="utf-8")
            meta.write(json.dumps({"code": code, "nom": nom, "marque": marque,
                                   "rayon": rayon, "nutriscore": ns, "source": "test"}) + "\n")
    col = I.collection_fiches(tmp_path / "index")
    I.indexer(I.lire_fiches(dossier), col, vectoriser=FAUX.embed_documents)
    return col


def test_les_fiches_des_codes_cites_sont_en_tete_avec_score_1(tmp_path):
    col = _collection(tmp_path)
    res = C.rechercher_comparaison(
        "Entre le produit 1111111111111 et le produit 2222222222222, lequel est le moins sucré ?",
        k=5, collection=col, vectoriser=FAUX.embed_documents)
    ids = [r["id"] for r in res]
    assert ids[0] == "fiche:1111111111111"
    assert ids[1] == "fiche:2222222222222"
    assert res[0]["score"] == 1.0 and res[1]["score"] == 1.0


def test_pas_de_doublon_et_k_respecte(tmp_path):
    col = _collection(tmp_path)
    res = C.rechercher_comparaison("Le produit 1111111111111 est-il sucré ?", k=2,
                                   collection=col, vectoriser=FAUX.embed_documents)
    ids = [r["id"] for r in res]
    assert len(ids) == len(set(ids)) == 2
    assert ids[0] == "fiche:1111111111111"


def test_sans_code_barres_ce_est_la_recherche_normale(tmp_path):
    col = _collection(tmp_path)
    res = C.rechercher_comparaison("une boisson peu sucrée", k=3,
                                   collection=col, vectoriser=FAUX.embed_documents)
    assert all(r["score"] < 1.0 for r in res)
