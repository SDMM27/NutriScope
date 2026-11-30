"""TP 20, point 3 : réponses du RAG sur le jeu de 30 questions, pour la grille de notation.

Pour chaque question de eval/questions.csv, appelle repondre_source() et écrit
resultats/reponses_rag.csv (id;type;question;reponse;sources). La notation (exactitude,
fidélité aux sources, refus des pièges) se fait ensuite en double aveugle entre équipes.

Usage : python -m src.eval.reponses [--k 5] [--moteur comparaison]
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from src.eval.retrieval import lire_questions
from src.rag.repondre import repondre_source

RACINE = Path(__file__).resolve().parents[2]
COLONNES = ["id", "type", "question", "reponse", "sources"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Réponses du RAG sur le jeu d'évaluation.")
    parser.add_argument("--questions", default=str(RACINE / "eval" / "questions.csv"))
    parser.add_argument("--sortie", default=str(RACINE / "resultats" / "reponses_rag.csv"))
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--moteur", choices=["chroma", "comparaison"], default="comparaison")
    args = parser.parse_args()

    moteur = None
    if args.moteur == "comparaison":
        from src.rag.comparaison import rechercher_comparaison as moteur

    questions = lire_questions(args.questions)
    lignes = []
    for q in questions:
        res = repondre_source(q["question"], k=args.k, moteur=moteur)
        lignes.append({
            "id": q["id"], "type": q["type"], "question": q["question"],
            "reponse": res["reponse"],
            "sources": "|".join(s["id"] for s in res["sources"]),
        })
        print(f"{q['id']} ok", flush=True)

    chemin = Path(args.sortie)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES, delimiter=";")
        w.writeheader()
        w.writerows(lignes)
    print(f"\n{len(lignes)} réponses dans {chemin}")


if __name__ == "__main__":
    main()
