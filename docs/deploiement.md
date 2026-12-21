# Déploiement

## Lancer NutriScope en local (TP 25)

Prérequis : Docker, `models/model.joblib` (produit par `uv run python -m src.ml.entrainer`),
les extraits Parquet dans `data/extracts/` et l'index des fiches dans `data/index/`.

```powershell
Copy-Item .env.example .env   # puis renseigner NUTRISCOPE_DB_PASSWORD
docker compose up --build
```

| Service | Image | Adresse sur le PC | Rôle |
|---|---|---|---|
| `db` | `postgres:17` | `localhost:5433` | base PostgreSQL, tables créées depuis `sql/schema.sql` au 1er démarrage |
| `vecteurs` | `chromadb/chroma:1.5.9` | `localhost:8001` | base vectorielle, sert l'index `data/index/` (collection `fiches`) |
| `api` | `Dockerfile` | `localhost:8000/docs` | FastAPI, lit le catalogue Parquet et la base |
| `appli` | `Dockerfile.app` | `localhost:8501` | Streamlit, appelle l'API via `http://api:8000` |

La base démarre vide. Pour la remplir depuis le PC (port 5433) :

```powershell
$env:NUTRISCOPE_DB_PORT = "5433"; uv run python -m src.load_database
```

Configuration : uniquement par variables d'environnement (`.env`, jamais commité ; modèle dans `.env.example`).
Données persistantes : volume Docker `pgdata` pour la base, dossiers `data/` montés en lecture pour le reste.

### Mesures (PC de la formation, Docker 29.9)

| Image | Taille | Build sans cache |
|---|---|---|
| `nutriscope-api` | 1,65 Go | 1 min 11 s |
| `nutriscope-appli` | 809 Mo | 45 s |
| `postgres:17` | 640 Mo | image officielle |
| `chromadb/chroma:1.5.9` | 826 Mo | image officielle |

L'image de l'appli n'installe que `streamlit` et `requests`.
Piste d'optimisation de l'API : elle installe toutes les dépendances du projet (chromadb, matplotlib, seaborn…),
dont elle n'utilise qu'une partie ; un groupe de dépendances réservé à l'API réduirait l'image.

## Chaîne CI/CD (TP 26)

Fichier : `.github/workflows/ci.yml`.

```
push / PR ─→ ci : ruff, pytest, Parquet (release data-v1), entraînement, F1 ≥ 0.84, artefact du modèle
         └─→ secrets : gitleaks sur tout l'historique Git

PR       ─→ verifier-image : build de l'image avec le modèle du run, test de /sante et du score avec PostgreSQL

main     ─→ publier-image : ghcr.io/sdmm27/nutriscope:<sha>
tag vX.Y.Z ─→ publier-image : ghcr.io/sdmm27/nutriscope:<sha> et :vX.Y.Z
           └─→ deployer-preprod : remplace le conteneur sur la machine de pré-production, vérifie /sante
```

Un job rouge arrête la suite : pas d'image publiée sans tests verts, F1 au-dessus du seuil et historique sans secret.

## Secrets

Aucun secret dans le code. Ceux du déploiement sont des secrets de l'environnement GitHub `preprod`
(Settings → Environments → preprod) :

| Secret | Contenu |
|---|---|
| `PREPROD_HOTE` | adresse de la machine de pré-production |
| `PREPROD_UTILISATEUR` | compte SSH sur cette machine |
| `PREPROD_CLE_SSH` | clé privée SSH réservée au déploiement |

La publication dans GHCR utilise le jeton automatique `github.token`.
Les identifiants PostgreSQL restent sur la machine, dans `~/nutriscope/.env`.

## Préparer la machine de pré-production (une seule fois)

1. Installer Docker et autoriser la clé publique de déploiement dans `~/.ssh/authorized_keys`.
2. `docker login ghcr.io` avec un jeton GitHub en lecture des packages.
3. Créer `~/nutriscope/.env` (`NUTRISCOPE_DB_HOST`, `NUTRISCOPE_DB_PASSWORD`…) et copier les extraits Parquet dans `~/nutriscope/extracts`.

## Déployer

```powershell
git tag v1.0.0
git push origin v1.0.0
```

## Journal des déploiements

| Date | Tag | Commit | Run | Vérification `/sante` | Résultat |
|---|---|---|---|---|---|
| | | | | | |
