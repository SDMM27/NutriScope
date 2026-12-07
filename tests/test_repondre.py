"""TP 19, étape 3 : repondre_source() — génération avec citations, testée sans LLM."""

import json

from src.rag import indexer as I
from src.rag import repondre as REP
from tests.faux_embeddings import FauxEmbeddings

FAUX = FauxEmbeddings()


class FauxClient:
    """Même contrat que ClientOllama.discuter ; enregistre le prompt reçu."""

    def __init__(self):
        self.messages = None

    def discuter(self, messages, outils):
        self.messages = messages
        return {"content": "D'après [1], le Nutri-Score est E."}


def _collection(tmp_path, avec_fiche=True):
    dossier = tmp_path / "fiches"
    dossier.mkdir()
    if avec_fiche:
        (dossier / "1111111111111.txt").write_text(
            "Produit : Pâte à tartiner — Marque A\nCode-barres : 1111111111111\n"
            "Nutri-Score : E\nSource : test\n", encoding="utf-8")
        (dossier / "metadonnees.jsonl").write_text(json.dumps(
            {"code": "1111111111111", "nom": "Pâte à tartiner", "marque": "Marque A",
             "rayon": "Épicerie sucrée", "nutriscore": "E", "source": "test"}) + "\n", encoding="utf-8")
    else:
        (dossier / "metadonnees.jsonl").write_text("", encoding="utf-8")
    col = I.collection_fiches(tmp_path / "index")
    I.indexer(I.lire_fiches(dossier), col, vectoriser=FAUX.embed_documents)
    return col


def test_reponse_cite_les_sources_et_le_prompt_contient_les_extraits(tmp_path):
    col = _collection(tmp_path)
    client = FauxClient()
    res = REP.repondre_source("Quel est le Nutri-Score du produit 1111111111111 ?", k=3,
                              collection=col, vectoriser=FAUX.embed_documents, client=client)
    assert "[1]" in res["reponse"]
    assert res["sources"] and res["sources"][0]["id"] == "fiche:1111111111111"
    prompt_user = client.messages[1]["content"]
    assert "1111111111111" in prompt_user          # l'extrait est dans le prompt
    assert "non renseignée" in client.messages[0]["content"]  # règle « jamais 0 » dans le système


def test_aucun_extrait_retourne_sources_vide_sans_appeler_le_llm(tmp_path):
    col = _collection(tmp_path, avec_fiche=False)
    client = FauxClient()
    res = REP.repondre_source("n'importe quoi", k=3, collection=col,
                              vectoriser=FAUX.embed_documents, client=client)
    assert res["sources"] == []
    assert "aucune source" in res["reponse"]
    assert client.messages is None  # le LLM n'a pas été appelé
