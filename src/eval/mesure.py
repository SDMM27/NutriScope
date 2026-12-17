"""TP 20 : mesure complète du retrieval sur eval/questions.csv — hit@k et MRR.

Pour chaque question ayant au moins une source attendue (fiche:... ou doc:...) :
  - attendus : les sources_attendues, séparées par "|" ;
  - trouves  : les ids rendus par le moteur, top k ;
  - rang     : position de la première source attendue trouvée (1 = première), vide si aucune ;
  - hit      : 1 si TOUTES les sources attendues sont dans le top k, sinon 0 ;
  - rr       : rang réciproque = 1 / rang (0 si aucune source trouvée).

Un attendu "doc:<nom>" est satisfait par n'importe quel extrait "doc:<nom>#<i>"
(voir normaliser_ids).

Usage, à la racine du dépôt :
  python -m src.eval.mesure                                  # référence : moteur chroma, k=5
  python -m src.eval.mesure --k 10                           # itération : k plus grand
  python -m src.eval.mesure --moteur comparaison             # itération : fiches des codes cités en tête
  python -m src.eval.mesure --sortie resultats/retrieval_apres.csv
"""

from __future__ import annotations

import argparse
import csv
from collections.abc import Callable
from pathlib import Path
from typing import Any

from src.eval.metriques import mrr, rang_reciproque
from src.eval.retrieval import lire_questions

RACINE = Path(__file__).resolve().parents[2]
COLONNES = ["id", "type", "attendus", "trouves", "rang", "hit", "rr"]


def attendus(sources: str | None) -> list[str]:
    """Les sources attendues d'une question : fiches (fiche:...) et documents (doc:...)."""
    return [s.strip() for s in (sources or "").split("|")
            if s.strip().startswith(("fiche:", "doc:"))]


def normaliser_ids(ids: list[str]) -> list[str]:
    """doc:nom#3 -> doc:nom : un attendu doc:nom est satisfait par n'importe quel extrait."""
    return [i.split("#")[0] if i.startswith("doc:") else i for i in ids]


def mesurer(questions: list[dict[str, str]], k: int,
            moteur: Callable[..., list[dict[str, Any]]]) -> list[dict[str, Any]]:
    lignes = []
    for q in questions:
        att = attendus(q.get("sources_attendues"))
        if not att:
            continue  # pièges sans source attendue : pas de retrieval à mesurer
        trouves = [r["id"] for r in moteur(q["question"], k=k)]
        norm = normaliser_ids(trouves)
        rr = rang_reciproque(att, norm)
        lignes.append({
            "id": q["id"], "type": q["type"],
            "attendus": "|".join(att), "trouves": "|".join(trouves),
            "rang": round(1 / rr) if rr > 0 else "",
            "hit": int(all(a in norm for a in att)),
            "rr": round(rr, 4),
        })
    return lignes


def synthese(lignes: list[dict[str, Any]]) -> dict[str, Any]:
    par_type: dict[str, list[float]] = {}
    for l in lignes:
        h, n, somme = par_type.setdefault(l["type"], [0, 0, 0.0])
        par_type[l["type"]] = [h + l["hit"], n + 1, somme + l["rr"]]
    couples = [(l["attendus"].split("|"), normaliser_ids(l["trouves"].split("|")))
               for l in lignes if l["trouves"]]
    return {
        "hit": sum(l["hit"] for l in lignes),
        "total": len(lignes),
        "mrr": round(mrr(couples), 4) if couples else 0.0,
        "par_type": {t: {"hit": int(h), "n": int(n), "mrr": round(s / n, 4)}
                     for t, (h, n, s) in par_type.items()},
    }


def ecrire(lignes: list[dict[str, Any]], chemin: str | Path) -> None:
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES, delimiter=";")
        w.writeheader()
        w.writerows(lignes)


def main() -> None:
    parser = argparse.ArgumentParser(description="Hit@k et MRR du retrieval sur le jeu d'évaluation.")
    parser.add_argument("--questions", default=str(RACINE / "eval" / "questions.csv"))
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--sortie", default=str(RACINE / "resultats" / "retrieval_complet.csv"))
    parser.add_argument("--moteur", choices=["chroma", "comparaison"], default="chroma")
    args = parser.parse_args()

    if args.moteur == "comparaison":
        from src.rag.comparaison import rechercher_comparaison as moteur
    else:
        from src.rag.recherche import rechercher as moteur

    questions = lire_questions(args.questions)
    lignes = mesurer(questions, args.k, moteur)
    ecrire(lignes, args.sortie)

    s = synthese(lignes)
    print(f"moteur={args.moteur}  k={args.k}")
    print(f"hit@{args.k} : {s['hit']} / {s['total']}    MRR : {s['mrr']}")
    for t, v in s["par_type"].items():
        print(f"  {t:<12} hit {v['hit']}/{v['n']}   mrr {v['mrr']}")
    echecs = [l for l in lignes if not l["hit"]]
    if echecs:
        textes = {q["id"]: q["question"] for q in questions}
        print("\nÉchecs :")
        for l in echecs:
            print(f"  {l['id']}  rang {l['rang'] or '—'}  rr {l['rr']}  {textes[l['id']]}")
    print(f"\nRésultats dans {args.sortie}")


if __name__ == "__main__":
    main()
