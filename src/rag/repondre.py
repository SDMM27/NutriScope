"""TP 19, étape 3 : répondre avec des sources — repondre_source().

Chaîne RAG complète : question -> rechercher() top-k -> génération LLM avec citations [n].

Contrat :
  repondre_source(question, k=5) -> {"reponse": str, "sources": [{"id", "score", "metadonnees"}]}
  - "sources" = les extraits utilisés, dans l'ordre : la citation [n] renvoie à sources[n-1] ;
  - aucun extrait retrouvé -> sources vide et réponse honnête : jamais de génération sans source ;
  - le modèle a interdiction d'inventer : une valeur absente se dit « non renseignée », jamais 0.

Usage, à la racine du dépôt :
  python -m src.rag.repondre "Le Nutri-Score est-il obligatoire sur les emballages en France ?"
  python -m src.rag.repondre "Combien de sucres dans le Mars (5000159407236) ?" --moteur comparaison
"""

from __future__ import annotations

import argparse
from typing import Any

from src.assistant.client_ollama import ClientOllama
from src.rag.embeddings import Vectoriseur
from src.rag.recherche import rechercher

SYSTEME = """Tu es l'assistant nutrition de NutriScope. Tu réponds aux questions sur les produits
alimentaires et la nutrition générale, en français, de façon courte et directe.
Règles :
- Appuie-toi UNIQUEMENT sur les extraits fournis dans le message utilisateur et cite-les [n].
- Ne jamais inventer de chiffre ni de fait. Une valeur absente ou « non renseignée » se dit
  « non renseignée » — jamais 0.
- Hors du périmètre (conseil médical personnalisé, sujet hors alimentation) : refuse poliment.
"""


def construire_prompt(question: str, resultats: list[dict[str, Any]]) -> list[dict[str, str]]:
    extraits = "\n\n".join(f"[{i + 1}] {r['id']}\n{r['texte']}" for i, r in enumerate(resultats))
    user = (f"Extraits retrouvés dans le corpus :\n\n{extraits}\n\n"
            f"Question : {question}\n\n"
            "Réponds en citant les numéros [n] des extraits utilisés.")
    return [{"role": "system", "content": SYSTEME}, {"role": "user", "content": user}]


def repondre_source(question: str, k: int = 5, *, moteur: Any = None, client: Any = None,
                    modele: str = "qwen3:8b", collection: Any = None,
                    vectoriser: Vectoriseur | None = None) -> dict[str, Any]:
    """Voir le contrat en tête de module. `moteur` et `client` servent aux tests."""
    moteur = moteur or rechercher
    resultats = moteur(question, k=k, collection=collection, vectoriser=vectoriser)
    if not resultats:
        return {"reponse": "Je n'ai trouvé aucune source dans le corpus pour répondre à cette question.",
                "sources": []}
    client = client or ClientOllama(modele=modele)
    message = client.discuter(construire_prompt(question, resultats), outils=None)
    return {
        "reponse": message.get("content", ""),
        "sources": [{"id": r["id"], "score": r["score"], "metadonnees": r["metadonnees"]}
                    for r in resultats],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Répond avec des sources (TP 19, étape 3).")
    parser.add_argument("question")
    parser.add_argument("-k", type=int, default=5)
    parser.add_argument("--moteur", choices=["chroma", "comparaison"], default="chroma")
    args = parser.parse_args()

    if args.moteur == "comparaison":
        from src.rag.comparaison import rechercher_comparaison as moteur
    else:
        moteur = None  # repondre_source prend rechercher par défaut

    resultat = repondre_source(args.question, k=args.k, moteur=moteur)
    print(resultat["reponse"])
    print("\nSources :")
    for i, s in enumerate(resultat["sources"], 1):
        print(f"  [{i}] {s['id']}  (score {s['score']})")


if __name__ == "__main__":
    main()
