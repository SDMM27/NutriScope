# Déploiement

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
