# API NutriScope — TP 23

L'API FastAPI expose les fiches produits, la prédiction du Nutri-Score, les substituts et l'assistant. La documentation interactive est disponible sur `http://127.0.0.1:8000/docs`.

## Démarrage

Depuis la racine du dépôt :

```powershell
uv run --locked uvicorn src.api.main:app --reload --reload-dir src
```

Prérequis selon la route :

- **Fiche et score** : PostgreSQL démarré, schéma et données chargés, extension DuckDB `postgres` disponible (`INSTALL postgres` une première fois, puis `LOAD postgres`). Configuration par `NUTRISCOPE_DB_HOST`, `NUTRISCOPE_DB_PORT`, `NUTRISCOPE_DB_NAME`, `NUTRISCOPE_DB_USER` et `NUTRISCOPE_DB_PASSWORD`.
- **Score** : artefact `models/model.joblib` produit par le TP 14. L'artefact doit contenir le pipeline scikit-learn attendu par `src/ml/nutriscore.py`.
- **Assistant** : cinq extractions Parquet présentes dans `data/extracts/` et Ollama disponible avec le modèle `qwen3:8b` (voir [ADR 0001](adr/0001-modele-et-mode-d-acces.md)).

L'API peut démarrer lorsque les Parquets ou le modèle sont absents. Seules les routes qui en dépendent répondent alors `503`; la fiche produit reste indépendante du catalogue Parquet.

## Routes

| Route | Fonction | État |
|---|---|---|
| `GET /produits/{code}` | Fiche relationnelle du produit | Active |
| `GET /produits/{code}/score` | Prédiction du modèle TP 14 et grade enregistré | Active si l'artefact est présent |
| `GET /produits/{code}/substituts` | Recherche de meilleures alternatives | `501`, en attente du TP 16 |
| `POST /assistant` | Réponse sur les produits avec sources consultées | Active si le catalogue et Ollama sont disponibles |

Un code-barres doit contenir de 8 à 14 chiffres. Une question d'assistant doit faire entre 1 et 500 caractères.

## Fiche produit — `GET /produits/{code}`

La route lit `products`, `brands`, `nutrients`, `products_categories` et `categories` dans PostgreSQL. Les catégories sont renvoyées dans l'ordre alphabétique. Les nutriments et les champs inconnus restent `null`; ils ne sont jamais remplacés par zéro. Les nombres sont arrondis à deux décimales.

| Statut | Cas |
|---|---|
| `200` | Produit trouvé |
| `404` | Code-barres absent de `products` |
| `422` | Code invalide |

Exemple de réponse :

```json
{
  "code": "3017620422003",
  "name": "Nutella",
  "brand": "Ferrero",
  "nutriscore_grade": "e",
  "nutriscore_score": 26,
  "completeness": 0.9,
  "categories": ["en:sugary-snacks", "en:sweets"],
  "nutrients": {
    "energy_kcal": 539.0,
    "proteins": 6.3,
    "carbohydrates": 57.5,
    "sugars": 56.3,
    "fat": 30.9,
    "saturated_fat": 10.6,
    "fiber": 2.8,
    "salt": 0.11
  }
}
```

## Prédiction — `GET /produits/{code}/score`

La réponse conserve séparément `predicted_grade` (sortie du modèle) et `nutriscore_grade` (valeur enregistrée dans la base). La confiance est la probabilité renvoyée par le pipeline pour la classe prédite.

La table PostgreSQL ne fournit pas toutes les variables du TP 14. `preparer_entree_produit()` conserve les valeurs manquantes et laisse le pipeline appliquer son prétraitement; les valeurs absentes ne sont pas assimilées à zéro. La prédiction doit donc être interprétée avec cette limite en tête.

| Statut | Cas |
|---|---|
| `200` | Produit et données nutritionnelles disponibles, modèle chargé |
| `404` | Produit inconnu ou sans aucun nutriment exploitable |
| `422` | Code invalide |
| `503` | Artefact `models/model.joblib` absent |

## Assistant — `POST /assistant`

Exemple de requête : `{"question": "Le Nutella est-il riche en sucre ?"}`. La réponse contient `answer`, les fiches consultées dans `sources` et le nom du modèle dans `model`.

| Statut | Cas |
|---|---|
| `200` | Réponse produite |
| `422` | Question vide ou trop longue |
| `503` | Catalogue Parquet absent, Ollama inaccessible, erreur ou délai dépassé |

Les sources donnent les codes des fiches utilisées, afin de vérifier les faits produits. L'assistant n'utilise pas l'historique entre deux requêtes HTTP.

## Mesures et validation

Les mesures consignées précédemment dans ce document ont été réalisées avec l'ancienne implémentation de `GET /produits/{code}` qui lisait le catalogue en mémoire. Elles ne décrivent pas la route actuelle, désormais alimentée par PostgreSQL; elles doivent être refaites. Aucune latence n'est publiée ici pour `/score`.

La capture `images/swagger.png` doit également être renouvelée après le lancement de cette version pour refléter les contrats et statuts présents.

Après disponibilité des services et artefacts, lancer les vérifications du dépôt :

```powershell
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked pytest -q
```
