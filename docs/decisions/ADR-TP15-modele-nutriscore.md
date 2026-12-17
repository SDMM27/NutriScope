# ADR TP15 — Modèle de prédiction du grade Nutri-Score

## Contexte

Le prototype estime le grade A–E déclaré dans Open Food Facts à partir des nutriments et des catégories. La liste d’entrées exclut notamment le score numérique, le grade, le code-barres et le nom.

L’expérience principale utilise le Parquet pédagogique du TP14, SHA-256 `342bce6908795ee77ee373047d4e2fa20d83f7181ab8ea119e5e37093d11640d`. Il compte 30 041 produits uniques, dont 24 076 en train et 5 965 en test. La préparation est ajustée dans chaque pli et les cinq plis stratifiés (graine 42) sont partagés. La forêt équilibrée reproduit les scores du TP14 à cinq décimales (0,85860 en CV et 0,85775 en test).

## Options considérées

| Modèle | F1 macro CV (écart-type) | F1 macro test | Accuracy test | Fit train (s) | Prédiction test (s) | Latence unitaire / lot (ms/produit) | Joblib (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Régression logistique | 0,76923 (0,00595) | 0,76838 | 0,80536 | 0,88 | 0,011 | 4,79 / 0,144 | 0,009 |
| Forêt aléatoire | 0,85640 (0,00469) | 0,85688 | 0,87477 | 2,14 | 0,086 | 8,83 / 0,346 | 80,711 |
| Forêt aléatoire équilibrée | 0,85860 (0,00468) | 0,85775 | 0,87360 | 2,23 | 0,086 | 8,76 / 0,356 | 81,188 |
| **Boosting histogramme, 31 feuilles et minimum 20 par feuille** | **0,89640 (0,00385)** | **0,89462** | **0,90947** | 2,06 | 0,049 | 8,33 / 0,253 | 1,749 |
| Boosting histogramme, 15 feuilles | 0,87761 (0,00539) | 0,87936 | 0,89723 | 1,48 | 0,040 | 7,57 / 0,269 | 0,894 |
| Boosting histogramme, minimum 50 par feuille | 0,89460 (0,00514) | 0,89267 | 0,90863 | 2,05 | 0,050 | 7,43 / 0,256 | 1,749 |
| XGBoost | 0,87000 (0,00482) | 0,87775 | 0,89522 | 1,00 | 0,023 | 4,64 / 0,167 | 1,903 |
| LightGBM | 0,88720 (0,00854) | 0,88521 | 0,90260 | 0,66 | 0,062 | 4,78 / 0,172 | 1,661 |

La recherche histogramme (trois configurations sur cinq plis) prend 25,0 s et conserve la configuration de référence. Le gain du réglage est nul, sous le seuil descriptif de deux écarts-types (0,00771). Le modèle de référence devance la forêt équilibrée sur chacun des cinq plis, avec un gain moyen de 0,03780 en F1 macro.

## Décision

**Nous retenons le boosting histogramme de référence de scikit-learn pour le prototype TP15.**

## Conséquences

Le modèle suit le classement CV et réduit la taille sérialisée d’environ 46 fois face à la forêt équilibrée. Son coût de réentraînement mesuré est proche de celui de la forêt et supérieur à celui de LightGBM. Il conserve la dépendance scikit-learn du TP14 pour l’inférence. Son explication par produit demande un audit des entrées ou une méthode d’attribution. La régression logistique offre des coefficients lisibles sur les variables transformées.

Les coûts sont mesurés sous Windows 11, Python 3.12.10, scikit-learn 1.9.1, XGBoost 3.4.1 et LightGBM 4.7.0. Les deux expérimentations se sont chevauchées. Les latences incluent la préparation locale et excluent le réseau et l’API. Joblib mesure la taille du pipeline ajusté sans compression. Le chargement dans un autre processus reste à valider avec la transformation d’énergie disponible dans un module importable.

Sur l’export reconstruit du 28 novembre (430 558 produits, SHA-256 `56c729c40f340e0ea246f3d1c0a6296d8c18019fd7c27e25263804c05110ac79`), la forêt équilibrée obtient le meilleur F1 macro (0,92497 en CV et 0,92868 en test) pour 666,783 MiB et 40,31 s de réentraînement. Le meilleur boosting histogramme atteint 0,91963 en CV et 0,91989 en test pour 1,745 MiB et 8,18 s. Le classement dépend du jeu et des catégories disponibles. Le test reconstruit compte 18 756 profils de variables également présents dans le train sous d’autres codes-barres.

## Déclencheurs de révision

Réévaluer sur un jeu indépendant si le barème, la source, la couverture par rayon ou le budget de latence changent. La [note de limites](../ml/limites_nutriscore.md) définit les cas d’abstention proposés et décrit les erreurs par rayon. Les scores du TP14 et du TP15 utilisent le même test pédagogique déjà consulté au TP14. Une confirmation de la généralisation demande un nouveau test, avec un split par familles de produits si ces groupes sont disponibles.
