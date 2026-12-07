"""Itération 1 du TP 20 : recherche renforcée pour les questions de comparaison.

Quand la question cite des codes-barres (13 chiffres), la fiche de chaque code cité
passe en tête des résultats (score 1.0, présence garantie), suivie des résultats
sémantiques habituels, sans doublon, tronqués à k.

Pourquoi : sur E10 et E12, une seule des deux fiches attendues apparaissait dans le
top 5 sémantique, alors que la question nomme explicitement les deux produits.

Usage : python -m src.rag.comparaison "Entre le Nutella (3017620422003) et le Mars (5000159407236), lequel contient le moins de sucres ?"
"""

from __future__ import annotations

import argparse
import re
from typing import Any

from src.rag.embeddings import Vectoriseur
from src.rag.indexer import collection_fiches
from src.rag.recherche import rechercher

CODE_BARRES = re.compile(r"\b\d{13}\b")


def rechercher_comparaison(question: str, k: int = 5, *, collection: Any = None,
                           vectoriser: Vectoriseur | None = None) -> list[dict[str, Any]]:
    """rechercher() + les fiches des codes-barres cités, en tête, score 1.0."""
    collection = collection if collection is not None else collection_fiches()
    codes = CODE_BARRES.findall(question)
    ids_cites = {f"fiche:{c}" for c in codes}

    resultats = [r for r in rechercher(question, k=k, collection=collection, vectoriser=vectoriser)
                 if r["id"] not in ids_cites]

    en_tete = []
    for code in codes:  # dans l'ordre de citation dans la question
        id_fiche = f"fiche:{code}"
        brut = collection.get(ids=[id_fiche], include=["documents", "metadatas"])
        if brut["ids"]:
            en_tete.append({
                "id": id_fiche,
                "score": 1.0,
                "texte": brut["documents"][0],
                "metadonnees": brut["metadatas"][0] or {},
            })
    return (en_tete + resultats)[:k]


def main() -> None:
    parser = argparse.ArgumentParser(description="Recherche renforcée comparaison (TP 20, itération 1).")
    parser.add_argument("question")
    parser.add_argument("-k", type=int, default=5)
    args = parser.parse_args()
    for rang, r in enumerate(rechercher_comparaison(args.question, k=args.k), 1):
        m = r["metadonnees"]
        print(f"{rang}. {r['score']:.3f}  {r['id']:<22}  {m.get('nom', '?')}")


if __name__ == "__main__":
    main()
