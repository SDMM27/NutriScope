# API NutriScope (TP 23)

L'API expose les briques du projet en HTTP/JSON : fiche produit, Nutri-Score prédit, substituts plus sains et assistant.
La documentation interactive générée par FastAPI (Swagger) fait foi : `http://127.0.0.1:8000/docs`.

![Documentation Swagger de l'API](images/swagger.png)

| Route | Rôle | Responsable |
|---|---|---|
| `GET /produits/{code}` | fiche produit issue du catalogue | Sacha |
| `GET /produits/{code}/score` | Nutri-Score prédit par le modèle du TP 14 | Clément |
| `GET /produits/{code}/substituts` | produits plus sains de la même famille (TP 16) | Clément |
| `POST /assistant` | question en langage naturel à l'assistant du TP 18 | Sacha |

## Lancer l'API

Depuis la racine du projet. La commande dépend du terminal :

| Terminal | Commande |
|---|---|
| Windows (`cmd` ou PowerShell) | `.venv\Scripts\python -m uvicorn src.api.main:app --reload --reload-dir src` |
| WSL (bash) | `.venv/Scripts/python.exe -m uvicorn src.api.main:app` |

Attendre `Application startup complete.` : le catalogue (1,25 million de produits) est chargé une seule fois au démarrage, en 6 s environ.
`POST /assistant` demande en plus qu'Ollama tourne avec le modèle `qwen3:8b` (voir [ADR 0001](adr/0001-modele-et-mode-d-acces.md)).

> Depuis un terminal WSL, `--reload` ne fonctionne pas : uvicorn redémarre le serveur avec un Ctrl+C Windows, qui n'arrive pas jusqu'au processus. L'ancien serveur reste alors actif sur le port 8000. Pour arrêter le serveur depuis WSL : `wmic.exe process where "CommandLine like '%uvicorn%'" call terminate`.

## Codes de retour communs

| Code | Signification |
|---|---|
| 200 | succès |
| 404 | produit inconnu du catalogue |
| 422 | requête invalide : code-barres qui n'est pas fait de 8 à 14 chiffres, question vide ou trop longue (plus de 500 caractères) |
| 501 | fonctionnalité pas encore disponible |
| 503 | assistant indisponible (Ollama arrêté, trop lent ou en erreur) |

## `GET /produits/{code}`

Renvoie la fiche d'un produit à partir de son code-barres.

**Exemple** : `GET /produits/3017620422003`

```json
{
  "code": "3017620422003",
  "name": "Nutella",
  "brand": "xx:nutella",
  "nutriscore_grade": "e",
  "nutriscore_score": 30,
  "completeness": 0.79,
  "categories": ["en:sugary-snacks", "en:sweets"],
  "nutrients": {
    "energy_kcal": 539.0, "proteins": 6.3, "carbohydrates": 57.5, "sugars": 56.3,
    "fat": 30.9, "saturated_fat": 10.6, "fiber": 3.68, "salt": 0.11
  }
}
```

| Cas | Code | Réponse |
|---|---|---|
| produit connu | 200 | la fiche ci-dessus |
| produit inconnu (`00000000`) | 404 | `{"detail": "Produit 00000000 inconnu"}` |
| code invalide (`abc`) | 422 | détail de l'erreur de validation |

**Règles de construction de la fiche**

- Les nutriments sont donnés pour 100 g, arrondis à 2 décimales.
- Une valeur absente du catalogue vaut `null`, jamais `0` : `0 g de sucre` serait une affirmation fausse.
- `categories` contient les groupes d'aliments (`food_groups_tags`, classification PNNS), ou `[]` si le produit n'en a pas.

**Source des données et choix**

La route lit le catalogue parquet (`data/extracts/`), chargé en mémoire au démarrage par `charger_catalogue()` : c'est la même fonction que celle de l'assistant.
Nous l'avons préféré à PostgreSQL pour trois raisons :
- pas de serveur de base de données à faire tourner ;
- une recherche en mémoire est rapide (15 ms en médiane, voir Latence) ;
- l'API reste en lecture seule.

Contreparties : 6 s de démarrage, la mémoire occupée par le catalogue, et un redémarrage nécessaire pour prendre en compte de nouvelles données.

**Limite connue** : `brand` contient le tag Open Food Facts de la marque (`xx:nutella`), pas un nom lisible (« Ferrero »). Cela vient de la colonne `brand_name` produite par l'ETL.

## `POST /assistant`

Pose une question en langage naturel sur les produits. L'assistant interroge le catalogue avec l'outil `chercher_produit` avant de répondre, et indique les fiches utilisées.

**Exemple** : `POST /assistant` avec `{"question": "Le Nutella est-il riche en sucre ?"}`

```json
{
  "answer": "Le Nutella est très riche en sucre : **56,3 g de sucre pour 100 g**. […]",
  "sources": ["fiche produit 80177173", "fiche produit 3017620420047", "fiche produit 3017620425035"],
  "model": "qwen3:8b"
}
```

| Cas | Code | Réponse |
|---|---|---|
| réponse obtenue | 200 | `answer`, `sources`, `model` |
| question vide ou de plus de 500 caractères | 422 | détail de l'erreur de validation |
| Ollama arrêté, trop lent ou en erreur | 503 | `{"detail": "Assistant indisponible : réessayez plus tard."}` |

**Comportement**

- `sources` liste les fiches renvoyées par l'outil `chercher_produit` pendant la conversation : on peut les relire avec `GET /produits/{code}` pour vérifier les chiffres de la réponse. La liste est vide si l'assistant n'a pas consulté le catalogue (question hors périmètre, par exemple).
- Chaque appel au modèle est limité à **30 s**. Au-delà, l'API répond 503 au lieu de laisser l'utilisateur attendre sans fin. L'assistant peut appeler le modèle jusqu'à 4 fois par question.
- L'API ne garde pas d'historique : chaque question est traitée seule.

**Limites connues**

- Une recherche par nom (« Nutella ») peut renvoyer plusieurs produits du catalogue, différents de celui qu'affiche `GET /produits/3017620422003`. La réponse peut donc citer des valeurs d'une autre fiche Nutella : les `sources` permettent de le voir.
- Le modèle peut commenter une valeur absente. Dans l'exemple ci-dessus, il écrit « pauvre en fibres (valeur absente du catalogue) » : c'est une affirmation qui n'est pas appuyée par les données.

## Latence

Mesurée avec `outils/mesurer_latence_api.py` (WSL : `.venv/Scripts/python.exe -m outils.mesurer_latence_api`) : de vraies requêtes HTTP vers le serveur local, avec le vrai Ollama.

| Route | n | médiane (ms) | p95 (ms) | max (ms) |
|---|---|---|---|---|
| `GET /produits/{code}` | 50 | 15 | 21 | 71 |
| `POST /assistant` | 5 | 7 638 | 19 513 | 22 453 |
| `GET /produits/{code}/score` | — | — | — | — |
| `GET /produits/{code}/substituts` | — | — | — | — |

Mesure du 02/12/2026, sur un poste Windows sans GPU. Le premier appel à l'assistant, non compté dans le tableau, a pris 14,8 s : c'est le temps qu'Ollama met à charger le modèle en mémoire.

**Méthode**

- On retient la **médiane**, que quelques requêtes anormalement lentes ne déforment pas, et le **p95** pour voir les cas les plus lents. La moyenne mélange les deux.
- Avec 5 questions, le p95 de l'assistant est presque égal au max : ce n'est qu'une indication. Le max mesuré (22,5 s) n'est pas une garantie : le vrai plafond est fixé par le timeout.

**Ce qui posera problème en production : l'assistant**

L'assistant est environ 500 fois plus lent que la fiche produit, et son cas le plus lent approche le timeout de 30 s. Options :

| Problème | Options |
|---|---|
| 7,6 s en médiane | afficher la réponse au fil de l'eau (streaming) ; modèle plus petit (`qwen3:4b`) ; GPU ; modèle hébergé (OpenRouter : environ 2 s dans l'ADR 0001, mais les questions partent chez un tiers) |
| cas lents proches du timeout | mesurer sur davantage de questions, puis ajuster le timeout ou réduire le nombre maximal d'appels au modèle |
| premier appel à 14,8 s | appel de chauffe au démarrage de l'API |

Côté application (TP 24) : afficher un indicateur de chargement pendant l'appel à l'assistant, et un message clair en cas de 503.

`GET /produits/{code}` ne pose pas de problème. Si le catalogue grossissait, on pourrait indexer le DataFrame par code pour éviter de parcourir toutes les lignes à chaque requête.
