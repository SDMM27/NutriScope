# Nutri-Score prédit — Limites et cas d’abstention

## Ce que le modèle sait faire

Sur les 5 965 produits test du Parquet pédagogique, le boosting histogramme sélectionné en CV atteint **0,89462 en F1 macro**, 90,95 % d’accuracy et 89,55 % d’accuracy équilibrée. Parmi les 540 erreurs, 478 (88,5 %) sont d’un cran, 53 de deux crans et 9 d’au moins trois crans. Le modèle imite les grades déclarés sur les fiches étiquetées. La qualité des estimations pour les produits sans grade reste inconnue.

Les codes-barres sont uniques sur l’ensemble du jeu. Parmi les lignes test, 503 ont un profil d’entrées identique à celui d’au moins une ligne train, valeurs manquantes comprises. Cela peut refléter des formulations communes ou des variantes sous des codes distincts. Le split pédagogique est conservé. Un test regroupé par familles de produits reste à faire.

## Les classes difficiles

Le grade B a le rappel le plus faible (81,1 %). Il est surtout confondu avec C (9,4 %) et A (9,1 %). Les couples déclaré → prédit les plus fréquents sont E→D (75), C→B (74), C→D (72), B→C (59) et B→A (57). Le [notebook](../../notebooks/ml_nutriscore_tp15.ipynb) contient les données de cinq erreurs voisines et leurs diagnostics provisoires. La marge entre les deux premières probabilités sert à repérer les fiches à examiner. Aucun seuil d’abstention calibré n’a été évalué.

## Les rayons non couverts

| Rayon | Train | Test | F1 macro | Erreurs d’au moins deux crans |
| --- | ---: | ---: | ---: | ---: |
| Alcoholic beverages | 33 | 10 | 0,389 | 2 |
| Sugary snacks | 5 138 | 1 349 | 0,820 | 7 |
| Fruits and vegetables | 1 660 | 403 | 0,822 | 12 |
| Cereals and potatoes | 2 661 | 603 | 0,829 | 7 |
| Composite foods | 2 082 | 494 | 0,839 | 3 |
| Fat and sauces | 1 770 | 422 | 0,888 | 5 |
| Beverages | 1 762 | 471 | 0,891 | 3 |
| Fish Meat Eggs | 4 384 | 1 110 | 0,900 | 12 |
| Milk and dairy products | 3 053 | 715 | 0,903 | 8 |
| Salty snacks | 1 533 | 388 | 0,913 | 3 |

Le rayon boissons alcoolisées compte 10 produits test et seulement trois grades déclarés. Dans les snacks sucrés, 875 fiches sur 1 349 sont E, contre 10 B. L’accuracy de 95,0 % y masque la difficulté sur les grades moins fréquents. Les rayons absents du tableau, dont les aliments infantiles, n’ont aucun produit évalué dans le test pédagogique.

## Quand suspendre l’estimation

- Masquer le grade prédit pour les boissons alcoolisées, les aliments infantiles et les rayons inconnus ou absents de l’évaluation. Vérifier l’éligibilité et le barème de la catégorie avant toute présentation d’un grade.
- Mettre en revue les fiches dont les nutriments essentiels manquent ou présentent une incohérence d’unité, de masse ou d’énergie. Demander les valeurs de l’étiquette avant d’afficher une estimation.
- Si une catégorie requiert une information absente comme la composition détaillée, s’abstenir tant que son barème et ses entrées restent indéterminés.
- Conserver le grade déclaré et sa provenance en cas de divergence avec une prédiction. Afficher la mention « grade prédit » pour les estimations autorisées. Valider la couverture et le taux d’erreur d’une politique d’abstention sur un jeu indépendant avant intégration.

Données © Open Food Facts contributors, licence ODbL 1.0.
