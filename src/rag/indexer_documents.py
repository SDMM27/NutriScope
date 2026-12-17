"""Indexation des documents longs découpés, dans la même collection (TP 19, étape 2).

Usage, à la racine du dépôt :
  python -m src.rag.indexer_documents                     # documents autorisés, index par défaut
  python -m src.rag.indexer_documents --reconstruire      # repart d'une collection vide
  python -m src.rag.indexer_documents --taille-max 1200 --chevauchement 150

Règle de licence (docs/ia/corpus.md) : seuls les documents dont la licence autorise le
découpage sont indexés. pnns_adultes et nutriscore_santefr restent HORS corpus tant que
le formateur n'a pas confirmé la licence.

Convention d'id : chaque extrait du document <nom>.txt a pour id "doc:<nom>#<i>" (i
commence à 0). Une source attendue "doc:<nom>" de eval/questions.csv est donc satisfaite
par n'importe quel extrait "doc:<nom>#<i>" (voir attendus_trouves dans src/eval/retrieval.py).
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Any

from src.rag.decoupage import decouper
from src.rag.embeddings import TAILLE_LOT, Vectoriseur, embed_documents
from src.rag.indexer import CHEMIN_INDEX, RACINE, collection_fiches

DOSSIER_DOCUMENTS = RACINE / "data" / "corpus" / "documents"

# docs/ia/corpus.md, 2026-11-17 : licence ouverte ou reproduction autorisée à usage pédagogique.
DOCUMENTS_AUTORISES = ("nutriscore_spf", "nutriscore_viepublique")


def lire_documents(dossier: str | Path = DOSSIER_DOCUMENTS,
                   noms: tuple[str, ...] = DOCUMENTS_AUTORISES,
                   taille_max: int = 800, chevauchement: int = 100) -> list[dict[str, Any]]:
    """Découpe chaque document autorisé en extraits : {"id": "doc:<nom>#<i>", ...}."""
    dossier = Path(dossier)
    documents: list[dict[str, Any]] = []
    for nom in noms:
        chemin = dossier / f"{nom}.txt"
        if not chemin.exists():
            raise FileNotFoundError(f"{chemin} introuvable : lancez d'abord python -m src.corpus.telecharger")
        extraits = decouper(chemin.read_text(encoding="utf-8"), taille_max=taille_max,
                            chevauchement=chevauchement)
        for i, extrait in enumerate(extraits):
            documents.append({
                "id": f"doc:{nom}#{i}",
                "texte": extrait,
                "metadonnees": {"source": nom, "type": "document", "extrait": i, "sur": len(extraits)},
            })
    return documents


def indexer_documents(documents: list[dict[str, Any]], collection: Any,
                      vectoriser: Vectoriseur = embed_documents,
                      taille_lot: int = TAILLE_LOT, bavard: bool = False) -> int:
    """Même contrat que indexer() : lots alignés, upsert (rejouable, sans doublon)."""
    for i in range(0, len(documents), taille_lot):
        lot = documents[i:i + taille_lot]
        collection.upsert(
            ids=[d["id"] for d in lot],
            embeddings=vectoriser([d["texte"] for d in lot]),
            documents=[d["texte"] for d in lot],
            metadatas=[d["metadonnees"] for d in lot],
        )
        if bavard:
            print(f"Indexé {i + len(lot)} / {len(documents)} extraits de documents…")
    return collection.count()


def main() -> None:
    parser = argparse.ArgumentParser(description="Découpe et indexe les documents de référence.")
    parser.add_argument("--documents", default=str(DOSSIER_DOCUMENTS))
    parser.add_argument("--index", default=str(CHEMIN_INDEX))
    parser.add_argument("--reconstruire", action="store_true", help="repart d'une collection vide")
    parser.add_argument("--taille-max", type=int, default=800)
    parser.add_argument("--chevauchement", type=int, default=100)
    args = parser.parse_args()

    documents = lire_documents(args.documents, taille_max=args.taille_max,
                               chevauchement=args.chevauchement)
    collection = collection_fiches(args.index, reconstruire=args.reconstruire)
    debut = time.perf_counter()
    total = indexer_documents(documents, collection, bavard=True)
    duree = time.perf_counter() - debut
    print(f"{len(documents)} extraits de {len(DOCUMENTS_AUTORISES)} documents indexés en {duree:.1f} s. "
          f"Collection : {total} entrées (fiches + documents).")


if __name__ == "__main__":
    main()
