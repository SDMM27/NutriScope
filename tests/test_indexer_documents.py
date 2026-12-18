from itertools import pairwise

"""TP 19, étape 2 : les documents longs sont découpés avec chevauchement, puis indexés.

Tourne sans Ollama : FauxEmbeddings remplace le vrai modèle (comme tests/test_rag.py).
"""

from src.rag import indexer_documents as ID
from src.rag.indexer import collection_fiches
from tests.faux_embeddings import FauxEmbeddings

FAUX = FauxEmbeddings()


def _dossier_documents(tmp_path):
    dossier = tmp_path / "documents"
    dossier.mkdir()
    long = "mot " * 700  # 2 800 caractères
    for nom in ("nutriscore_spf", "nutriscore_viepublique", "pnns_adultes", "nutriscore_santefr"):
        (dossier / f"{nom}.txt").write_text(f"Document {nom}\n{long}", encoding="utf-8")
    return dossier


def test_seuls_les_documents_autorises_sont_lus(tmp_path):
    docs = ID.lire_documents(_dossier_documents(tmp_path))
    sources = {d["metadonnees"]["source"] for d in docs}
    assert sources == {"nutriscore_spf", "nutriscore_viepublique"}


def test_un_document_long_est_decoupe_avec_chevauchement(tmp_path):
    docs = ID.lire_documents(_dossier_documents(tmp_path), taille_max=800, chevauchement=100)
    un = [d for d in docs if d["id"].startswith("doc:nutriscore_spf#")]
    assert [d["id"] for d in un] == [f"doc:nutriscore_spf#{i}" for i in range(len(un))]
    assert len(un) > 1, "un document long doit produire plusieurs extraits"
    assert all(len(d["texte"]) <= 800 for d in un)
    for a, b in pairwise(un):
        assert a["texte"][-100:] == b["texte"][:100]


def test_indexation_rejouable_sans_doublon(tmp_path):
    docs = ID.lire_documents(_dossier_documents(tmp_path))
    col = collection_fiches(tmp_path / "index")
    n = ID.indexer_documents(docs, col, vectoriser=FAUX.embed_documents)
    assert col.count() == n == len(docs)
    ID.indexer_documents(docs, col, vectoriser=FAUX.embed_documents)
    assert col.count() == len(docs)
