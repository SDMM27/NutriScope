# Journal de bord — NutriScope

Ce journal sert à garder une trace de l'évolution de NutriScope au fil du projet.

L'objectif n'est pas de refaire la documentation technique. On y note plutôt ce que nous avons fait, comment nous nous sommes réparti le travail, les problèmes rencontrés, les solutions trouvées et les décisions qui ont fait évoluer le projet.

---

# Juillet — Démarrage

## Semaine du 29 juillet

### Ce qu'on fait

Le projet NutriScope commence avec la constitution de l'équipe et la découverte du sujet.

Nous partons sur l'idée d'une application capable de donner rapidement des informations sur un produit alimentaire, mais aussi d'aller plus loin qu'un simple Nutri-Score : explication du score, comparaison avec d'autres produits, substitution et, plus tard, assistant basé sur un RAG.

Pour commencer, nous devons surtout comprendre les données Open Food Facts et mettre en place le dépôt du projet.

### Répartition

* **Clément** : mise en place du dépôt, premières réflexions sur l'architecture et exploration technique.
* **Sacha** : exploration des données Open Food Facts et premières recherches sur les formats disponibles.

### Ce qui nous pose problème

Le dataset est beaucoup plus important que ce que nous avions imaginé. Il ne s'agit pas simplement d'un CSV que l'on peut charger tranquillement avec pandas.

Nous devons donc rapidement réfléchir à une manière de travailler avec beaucoup de données sans essayer de tout charger en mémoire.

### Ce qu'on décide

Nous allons travailler avec le format Parquet et utiliser DuckDB pour pouvoir interroger les données directement.

C'est un premier choix important : plutôt que de réduire immédiatement les données simplement parce qu'elles sont volumineuses, nous cherchons d'abord une manière de les exploiter correctement.

---

# Août — Comprendre les données

## Semaine suivante

### Ce qu'on fait

Nous passons beaucoup de temps à explorer le contenu du dataset.

Au début, nous pensions surtout chercher les colonnes dont nous aurions besoin. En réalité, nous découvrons progressivement que certaines informations sont beaucoup moins simples qu'elles n'en ont l'air.

Les nutriments sont notamment regroupés dans des structures particulières et certaines informations existent sous plusieurs formes.

### Répartition

* **Sacha** continue principalement l'exploration et l'extraction des données.
* **Clément** travaille davantage sur la façon dont les données pourront être exploitées ensuite par la base et les futures fonctionnalités.

### Problème rencontré

Une difficulté apparaît assez vite : il est facile de sélectionner des colonnes simplement parce qu'elles semblent intéressantes, mais beaucoup plus difficile de savoir si elles seront réellement utiles au projet.

Nous commençons donc à regarder les fonctionnalités une par une pour éviter de conserver énormément de données sans raison.

### Ce qu'on apprend

Le projet va finalement être autant un travail de **compréhension et de préparation des données** qu'un projet d'IA.

C'est un point qui n'était pas forcément aussi évident au début.

---

# Fin août — Définir le périmètre

## Semaine du 25 août

### Ce qu'on fait

Nous essayons maintenant de répondre à une question simple : **sur quels produits NutriScope doit-il réellement travailler ?**

Le catalogue Open Food Facts est trop large pour essayer de tout couvrir.

Après exploration, nous retenons six grands rayons comme base du projet :

* boissons ;
* produits laitiers ;
* céréales et petit-déjeuner ;
* biscuits et snacks ;
* plats préparés et conserves ;
* sauces et condiments.

Ce choix doit nous permettre d'avoir des produits suffisamment différents tout en gardant un projet raisonnable.

### Répartition

À ce stade, la séparation des tâches commence à être plus claire :

* **Sacha** prend principalement en charge le travail d'extraction et de manipulation du dataset ;
* **Clément** prend davantage en charge la partie structure du projet, base de données, nettoyage et organisation technique.

Cette répartition n'est pas totalement rigide : nous continuons à discuter ensemble des décisions qui ont un impact sur l'ensemble du projet.

### Problème

Les catégories Open Food Facts ne correspondent pas directement à nos six rayons.

Il faut donc éviter de faire un mapping arbitraire.

### Décision

Nous gardons les six rayons comme objectif, mais nous voulons valider leur contenu à partir des données réelles : quantité de produits disponibles, qualité des informations nutritionnelles, images disponibles et chevauchement entre catégories.

---

# Semaine suivante — Le profiling change notre vision

### Ce qu'on fait

Nous commençons à mesurer réellement la qualité des données.

Le périmètre France représente environ **1,25 million de produits**.

Nous regardons notamment les valeurs manquantes, les doublons, les valeurs aberrantes et la disponibilité des informations dont nous aurons besoin plus tard.

### Ce qui nous surprend

Nous trouvons des valeurs impossibles dans plusieurs nutriments : valeurs négatives, valeurs supérieures à 100 g pour 100 g de produit, incohérences entre les différentes valeurs d'énergie, etc.

Nous découvrons également que certaines informations que nous pensions pouvoir utiliser facilement sont en réalité très incomplètes.

### Pourquoi c'est important

Cela change notre façon de voir la suite du projet.

Au départ, nous pensions pouvoir rapidement passer de l'extraction au machine learning.

Nous comprenons maintenant qu'il faut d'abord construire une donnée suffisamment fiable pour que les modèles aient un sens.

---

# Début septembre — Jalon J1

## Semaine du 1er septembre

### Ce qu'on fait

Nous finalisons le premier jalon du projet.

Le dépôt commence à prendre sa structure définitive et nous avons maintenant une meilleure vision de ce que nous voulons faire avec les données.

Nous commençons également à formaliser nos choix dans les différents documents plutôt que de les garder uniquement dans nos discussions.

### Répartition

* **Clément** : architecture, organisation du dépôt et réflexion sur la future base.
* **Sacha** : données et extraction.
* **Ensemble** : validation du périmètre et des grandes fonctionnalités.

### Ce qu'on retient

Nous décidons notamment de ne pas utiliser directement le Nutri-Score comme variable d'entrée des futurs modèles.

Il doit rester une référence ou une cible, et non une information permettant de donner indirectement la réponse au modèle.

Cette décision est importante car elle évite de construire un modèle qui semblerait performant uniquement parce qu'on lui donne déjà une partie de la réponse.

---

# Septembre — Structurer le projet

## Semaine du 8 septembre

### Ce qu'on fait

Nous passons progressivement de l'exploration à la conception du projet.

Il faut maintenant réfléchir à la manière dont les données vont circuler entre les différentes parties de NutriScope.

On commence notamment à réfléchir à la séparation entre les produits, les marques, les catégories et les informations nutritionnelles.

### Problème

Le fichier Open Food Facts est pratique pour stocker beaucoup d'informations, mais il n'est pas forcément adapté tel quel à la base de données de notre application.

Certaines informations sont répétées et certaines colonnes contiennent plusieurs valeurs.

### Solution

Nous décidons de transformer progressivement ces données avant de les charger en base.

L'objectif n'est pas de reproduire exactement le fichier Open Food Facts, mais de construire une structure qui correspond mieux à notre projet.

---

# Semaine du 15 septembre — Jalon J2

### Ce qu'on fait

Nous travaillons sur le cadrage du projet et sur le backlog.

Nous commençons à avoir une vision plus concrète de la suite : nettoyage des données, base, machine learning, RAG puis application.

### Répartition

La répartition des tâches devient progressivement plus naturelle.

**Sacha** reste principalement concentré sur l'extraction et les données sources.

**Clément** travaille davantage sur le traitement des données, la base et la coordination des différentes briques.

Cette organisation permet d'avancer en parallèle plutôt que de travailler systématiquement sur les mêmes fichiers.

### Difficulté

Nous constatons que certaines décisions prises au début doivent être réexaminées lorsque nous regardons les données de plus près.

C'est parfois frustrant, mais cela évite de construire trop tôt quelque chose sur de mauvaises hypothèses.

---

# Fin septembre — Préparer le nettoyage

## Semaine du 22 septembre

### Ce qu'on fait

Nous préparons le travail de nettoyage des données.

Nous savons maintenant que nous ne pouvons pas simplement supprimer toutes les lignes contenant une anomalie.

Un produit peut être parfaitement exploitable même si une seule de ses informations nutritionnelles est incorrecte ou absente.

### Décision

Nous décidons donc de raisonner **règle par règle**.

Lorsqu'une valeur est manifestement fausse mais que le produit reste intéressant, nous préférons corriger ou supprimer uniquement cette valeur plutôt que supprimer tout le produit.

Lorsqu'une erreur peut être corrigée de manière fiable, nous la corrigeons.

Et lorsqu'une information essentielle est trop incertaine pour être corrigée, le produit peut finalement être écarté.

Cette stratégie est directement liée à ce que nous avons observé pendant le profiling.

---

# Fin septembre / début octobre — TP9

## Semaine du 29 septembre

### Ce qu'on fait

Nous passons réellement à l'implémentation du nettoyage.

C'est une étape importante parce que nous devons maintenant transformer les décisions prises précédemment en règles concrètes et vérifiables.

Nous ajoutons également des tests pour vérifier que les règles fonctionnent dans les cas normaux, mais aussi dans les cas un peu tordus que nous avons rencontrés pendant l'exploration.

### Problèmes rencontrés

Certains cas sont moins simples qu'ils en ont l'air.

Par exemple, une valeur aberrante ne signifie pas forcément que tout le produit est mauvais. Il faut déterminer si le problème vient d'une seule donnée, d'une unité mal interprétée ou d'un produit réellement inexploitable.

Nous avons également rencontré des problèmes de doublons : deux fiches peuvent correspondre au même produit, mais certaines fiches sont plus complètes que d'autres.

### Solution

Nous décidons de privilégier la fiche la plus complète lorsqu'il s'agit simplement d'un doublon.

Pour certains codes internes qui ne permettent pas d'identifier correctement le produit, nous préférons ne pas les conserver plutôt que de créer une fausse unicité.

Ces choix permettent ensuite à la base de garder une structure cohérente.

---

# Semaine du 6 octobre — Repenser le chemin des données

### Ce qu'on comprend

Une nouvelle question apparaît alors que nous avançons dans le TP9 :

**à quel moment doit-on découper les données en plusieurs fichiers ?**

Au début, nous pensions pouvoir extraire directement plusieurs fichiers depuis le Parquet puis les nettoyer séparément.

En avançant, cela paraît moins intéressant.

Nous préférons maintenant avoir une chaîne plus claire :

**Open Food Facts → extraction France → nettoyage → données propres → découpage → chargement en base**

Cela permet de faire le nettoyage sur une base commune avant de créer les différentes tables nécessaires à la base de données.

### Pourquoi ce changement

Cette organisation évite de nettoyer plusieurs fois les mêmes données et surtout de risquer d'avoir des incohérences entre les différents fichiers.

Le fichier propre intermédiaire devient donc une étape importante du pipeline, même s'il ne s'agit pas forcément d'un fichier définitif du projet.

---

# Semaine du 6 octobre — Aujourd'hui

### Où nous en sommes

Nous sommes encore dans la partie data du projet.

La base commence à avoir une structure claire, avec une séparation entre les produits, les marques, les catégories et les nutriments.

Mais nous n'avons pas encore fini de stabiliser toute la chaîne de données.

C'est probablement la partie du projet qui nous aura demandé le plus de réflexion jusqu'ici, alors qu'elle est assez peu visible lorsqu'on imagine simplement l'application finale.

### Ce qui reste à faire

La priorité est maintenant de terminer proprement le pipeline :

1. récupérer le périmètre France ;
2. appliquer le nettoyage ;
3. produire le jeu de données propre ;
4. préparer les données nécessaires à la base ;
5. charger la base ;
6. vérifier que les résultats sont cohérents.

Ensuite seulement, nous pourrons réellement nous concentrer sur les modèles et les fonctionnalités IA.

## 14–15 octobre 2026 — Finalisation et fusion du TP9

**Contributeur principal : Clément Welsch — PR #52**

### Contexte

Cette étape clôture les derniers travaux de nettoyage des données du TP9. Elle porte sur le traitement des catégories, la génération des comptes rendus et la validation du pipeline de nettoyage.

### Modifications réalisées

Les changements apportés comprennent :

* la gestion des catégories vides dans les colonnes disponibles ;
* la prise en charge des DataFrames dont certaines colonnes de catégories sont absentes ;
* la correction de la génération des rapports de nettoyage ;
* la correction de problèmes liés aux comptes rendus et aux doublons ;
* la mise à jour du notebook TP9 ;
* l'ajout de tests pour valider le pipeline complet.

### Validation

La suite de tests automatisés a été exécutée avec la commande suivante :

```bash
python -m pytest -v
```

**Résultat : 43 tests réussis.**

Les tests couvrent notamment le comportement des règles de nettoyage, l'idempotence du pipeline, la gestion des doublons, le calcul des comptes rendus et la génération du rapport.

### Fusion

La pull request #52, intitulée `TP9: finalize category cleaning and report generation`, a été fusionnée le 15 octobre 2026.

Cette fusion intègre les modifications de la branche `Klement/feat/9_3_categories` dans la branche cible du projet et clôture cette étape de développement du TP9.

### Résultat

Le pipeline de nettoyage dispose désormais de règles organisées, d'un mécanisme de suivi des transformations et d'une suite de tests automatisés permettant d'en vérifier le comportement.

Les travaux de nettoyage sont ainsi intégrés au développement commun du projet. Toute évolution ultérieure devra préserver les garanties établies par les tests et maintenir la cohérence entre le code, la documentation et les données produites.

## 15 octobre 2026 — Branchement du nettoyage TP9 au pipeline ETL

**Branche : `9_4_integration_pipeline_nettoyage`**

### Contexte

Les règles TP9 et le rapport avant/après existaient, mais le chemin qui préparait les cinq fichiers Parquet pour PostgreSQL ne les appelait pas. Le rapport dépendait également d'un fichier intermédiaire qui n'était pas produit par l'extraction courante.

### Modifications réalisées

* DuckDB projette les champs nécessaires et filtre le périmètre France en une lecture de la source.
* Une préparation commune applique `nettoyer()` avant de construire les tables produits, marques, catégories, relations et nutriments.
* Les cinq Parquets et le rapport sont produits à partir du même résultat de nettoyage; le chargement appelle cette préparation avant l'insertion.
* Les noms de nutriments sont convertis explicitement vers le schéma SQL et les protections d'intégrité du chargeur sont conservées.
* Les codes sont normalisés avant déduplication : conversion en texte, retrait des NUL et des espaces en bordure. Les espaces internes sont conservés. Le rapport indique les codes normalisés.
* En l'absence de `pnns_groups_1`, aucune catégorie alcoolisée n'est supposée et le contrôle énergétique 4/4/9 s'applique.

### Validation

La commande `& ".\.venv\Scripts\python.exe" -m pytest -q` a réussi avec **49 tests**. Les tests couvrent les règles de nettoyage, le filtrage France sur un fichier synthétique, la propagation des corrections, la déduplication après normalisation et la cohérence des relations.

Le traitement complet des 7,7 Go et le chargement PostgreSQL n'ont pas été exécutés. Les volumes de production restent donc à valider.

### Résultat

La branche fournit une chaîne reproductible depuis le Parquet source jusqu'aux cinq fichiers attendus par le chargeur, ainsi que la documentation de lancement dans `docs/data/pipeline_tp9.md`.

## 15–19 octobre 2026 — Validation du pipeline complet TP9

### Exécution sur le jeu complet

Le pipeline a été exécuté sur `data/food.parquet`. DuckDB a projeté **1 273 567 lignes françaises** ; après nettoyage et suppression de 28 doublons, **1 273 539 produits** ont été conservés. Les cinq Parquets destinés au chargeur et le rapport avant/après ont été produits.

Les Parquets ont été contrôlés : les produits, nutriments, marques, catégories et relations n'ont pas de clés dupliquées. Aucun lien orphelin n'a été détecté entre les produits et les marques, les produits et les catégories, ou les produits et leurs nutriments.

La source actuelle ne fournit pas `pnns_groups_1`. Pour conserver une analyse utile, le rapport utilise `food_groups_tags` ; les produits pouvant avoir plusieurs groupes, les pourcentages ne sont pas exclusifs et ne s'additionnent pas nécessairement à 100 %.

### Tests et chargement PostgreSQL

Le 19 octobre, la suite complète a réussi : **54 tests passés**, dont les nouveaux cas qui refusent les codes produits dupliqués, nuls ou vides avant le vidage de la base. L'environnement `.venv` du dépôt référence un interpréteur Python qui n'est plus présent ; les tests ont été lancés avec un Python 3.12 disponible et les dépendances déjà installées dans `.venv\Lib\site-packages`.

Le 19 octobre, les cinq Parquets ont été chargés dans PostgreSQL 17 après remplacement du jeu précédent. Les tables contiennent 104 862 marques, 56 groupes alimentaires, 1 273 539 produits, 1 149 684 relations produits-groupes et 1 273 539 lignes de nutriments.

Les contrôles directs n'ont révélé ni doublons de clés, ni clés étrangères orphelines, ni valeurs nutritionnelles hors bornes. Les cinq requêtes du notebook TP4 ont été rejouées. La requête « produits sans catégorie » en compte 713 835 (56,1 %), cohérent avec le rapport. La requête de complétude par rayon a ensuite été actualisée pour utiliser les groupes `food_groups_tags` retenus pour les six rayons. Les boissons alcoolisées en sont exclues, même si un produit porte également un tag de boisson ; un produit multi-groupes peut compter dans plusieurs rayons. L'exécution sur PostgreSQL renvoie les six rayons : 47 595 boissons (70,3 % avec Nutri-Score), 64 043 produits laitiers (84,9 %), 58 540 céréales et petit-déjeuner (82,7 %), 149 514 biscuits et snacks (81,0 %), 42 740 plats préparés et conserves (89,7 %) et 39 826 sauces et condiments (79,0 %).


---

# Bilan provisoire

Après plusieurs semaines, NutriScope est assez différent de l'idée que nous avions au départ.

Nous pensions surtout construire une application autour de la nutrition et de l'IA.

Pour l'instant, une grande partie du travail consiste à comprendre les données, se mettre d'accord sur ce qu'on veut réellement garder et trouver une manière fiable de les faire circuler dans le projet.

Ce n'est pas forcément la partie la plus spectaculaire, mais elle conditionne tout ce qui viendra ensuite.

Et surtout, nous avons déjà appris quelque chose d'important : **une bonne idée d'IA ne suffit pas si les données sur lesquelles elle repose ne sont pas maîtrisées.**

La suite du projet permettra de voir si tout ce travail de préparation nous fait réellement gagner du temps lorsque nous commencerons le machine learning et le RAG.

Il nous reste donc à choisir entre le format JSONL et le format Parquet.
L'avantage de Parquet est qu'il est plus léger, et donc plus rapide. Si on veut lire quelques colonnes d'un fichier au format Parquet, il va lire uniquement les colonnes que l'on veut. Alors qu'en JSONL, il va parcourir chaque ligne entièrement. 
En outre, l'objectif est d'intégrer les données dans un framework SQL (DuckDB ou PostgreSQL), et JSONL n'est pas forcément adapté pour les analyses SQL ou pandas. Alors que comme le cahier des charges du TP l'indique, les fichiers Parquet sont recommandés car ils s'intègrent très bien avec DuckDB.

## EDA de référence — TP 10 (30/09)
**Fait** : EDA de référence complète (`notebooks/eda_reference.ipynb`), fonctions de calcul testées dans `src/eda_lib.py` (34 tests verts), synthèse d'une page et registre d'hypothèses dans `docs/data/`.
**Décidé** : features du TP 14 (saturés, énergie, lipides, sucres, sel, glucides ; sodium retiré ; rayon donné au modèle) ; deux nouveaux drapeaux pour le nettoyage du TP 9 ; sort du rayon `unknown` (20,5 %) renvoyé au TP 12. Tout lien nutriment ↔ score est relu par rayon (paradoxe de Simpson).
**Bloqué** : travail sur le nettoyage minimal faute du TP 9 ; les rayons `pnns_groups_1` de l'échantillon devront être retrouvés dans le Parquet complet via `food_groups_tags` (TP 12).
## Parquet & DuckDB — TP 12 (20/10)
**Fait** : nettoyé → Parquet ZSTD partitionné par rayon (12 partitions, 1 273 539 lignes, 48 Mo contre 239 Mo en CSV) ; cinq contrôles rejoués en DuckDB ; benchmark pandas / SQLite / DuckDB ; `docs/data/architecture.md` ; export `features_nutriscore_20261020.parquet` (461 698 lignes) ; 18 tests.
**Décidé** : rayon = food group OFF de niveau 1 (`pnns_groups_1` est vide dans `food.parquet`) ; `unknown` reste une partition (56 %) ; base du benchmark = SQLite construite depuis le CSV nettoyé (PostgreSQL n'était pas démarré) ; préparation du CSV (`preparer_csv.py`) séparée de la conversion ; un `<export>.schema.json` par export daté, pour qu'un nouvel export ne réécrive pas la description d'un ancien.
**Bloqué** : rien ; 319 sucres > glucides et 339 saturés > lipides (tolérance 0,5 g du TP 9) restent listés dans le contrôle 4, à trancher au TP 9.

## Architecture de l'assistant — TP 18 (09/11)
**Fait** : prototype d'appel outillé `src/assistant/` (outil `chercher_produit` conforme au contrat, boucle bornée à 4 tours, filtre médical, vérificateur de chiffres, mémoire de conversation bornée à 3 échanges, recherche par mots sur nom et marque, 73 tests) branché sur `qwen3:8b` (Ollama), client OpenRouter ajouté et comparaison exécutée dans `notebooks/tp18_assistant_llm.ipynb` sur le catalogue réel avec `openai/gpt-oss-20b:floor`, ADR 0001 et `docs/assistant_architecture.md`.
**Problème** : sans prompt système, `qwen3:8b` (`think: false`) n'appelle jamais l'outil (0/5) ; avec, il appelle bien l'outil mais écrit « ne contient pas de fibres » pour une valeur absente et affirme qu'aucune alternative n'existe sans avoir cherché ; la comparaison OpenRouter est limitée à deux questions et ne constitue pas un benchmark général ; 27 codes en double dans les extraits.
**Suite** : renforcer le prompt sur `null` et la recommandation puis rejouer la démo comparative ; brancher le moteur de substitution du TP 16 comme outil (TP 21).

## Assistant — TP18, partie 1 (09/11/2026)
**Fait** : copie de l’énoncé original dans `docs/tps/README_tp_18.md` et création du notebook pédagogique `notebooks/other/clement/tp18_1_architecture_assistant_guide.ipynb` : exercices d’architecture, contrat, garde-fous, catalogue, boucle outillée bornée et préparation de l’ADR.
**Problème** : les exercices restent à compléter ; aucun appel de modèle ni démonstration réelle n’a été exécuté. La substitution TP16 reste différée ; l’export ML ne fournit pas de nom produit et filtre les manquants, donc la source de recherche doit être inspectée avant intégration.
**Suite** : compléter progressivement les exercices indépendants, rédiger architecture et ADR avec une mesure réelle, puis réunir les intégrations et les preuves manquantes dans une seconde partie pour clore le TP18.

## Scanner d'étiquettes — bloc 1 (16/11/2026)
**Fait** : entrée photo `repondre_photo`, OCR Windows, extraction avec le vrai `qwen3:8b`, preuves contrôlées et aiguillage déterministe ; 39 tests verts ; mesures des paliers 3 et 6 sur trois images synthétiques, plus une vraie face avant sans tableau. Voir `docs/scanner.md` et `docs/mesures_scanner.md`.
**Problème** : sujet/contrat/photos du 12/11 absents ; contrat local reconstitué, aucune conformité officielle annoncée. `.venv` Python 3.12 cassé : tests exécutés avec un Python 3.13 existant et mesures avec un snapshot réel du catalogue ; précision sur vrais tableaux et catalogue complet non validée.
**Suite** : réparer l'environnement du catalogue, récupérer trois photos réelles annotées, remesurer et comparer au contrat du formateur avant de déclarer le bloc entièrement validé ; conserver l'assistant texte actuel pour la mesure sans RAG du bloc 2.

## Scanner — environnement autonome et catalogue complet (16/11/2026)
**Fait** : environnement hors ligne `.venv-scanner` préparé et vérifié (Python 3.13.14), backend exact DuckDB sur les Parquets complets (1 247 309 codes distincts), 45 tests verts ; mesures des paliers 3/6 avec le catalogue complet, historique et compte rendu mis à jour.
**Problème** : le `.venv` Python 3.12 historique n'a pas pu être réparé faute de téléchargement autorisé ; recherche OCR dans 3 500 images locales, diagnostic de trois vraies photos : 2/3, un tableau espagnol lisible à l'œil échoue à l'OCR/extraction. Aucun mauvais rattachement. Pas de vraie photo réunissant tableau et identité pour démontrer `verifie`.
**Suite** : obtenir des photos nettes avec tableau et identité, améliorer la conservation de l'alignement des libellés/valeurs et remesurer ; contrat officiel toujours à récupérer. Les images synthétiques ne valent pas validation terrain.

## Scanner — recherche de photos publiques (16/11/2026)
**Fait** : photo réelle française Charal téléchargée depuis Houra, examinée et mesurée avec le vrai modèle et le catalogue complet ; source, empreinte, manifest et résultat conservés.
**Problème** : l'OCR échoue sur les petits caractères du tableau (illisible au lieu de non_verifie) ; les premiers liens Nutella prétendument nutritionnels montraient en réalité une face avant. Aucun faux succès annoncé.
**Suite** : améliorer le prétraitement/la disposition OCR et poursuivre la recherche d'un cadrage contenant aussi le nom catalogue complet ; il n'est pas nécessaire de demander une image utilisateur pour commencer ces essais.

## Scanner — géométrie OCR et garde-fous de lecture (16/11/2026)
**Fait** : conservation des mots/rectangles OCR, agrandissement en mémoire des petites images, reconstruction des lignes, normalisation bornée des en-têtes 1 OOg, libellés FR/ES et codes EAN groupés ; 53 tests verts ; remesures avec le vrai qwen3:8b et le catalogue complet, attentes inchangées : 3/3 synthétiques et 3/4 photos réelles, aucun mauvais rattachement.
**Problème** : Charal reste illisible, malgré les essais de contraste, grille, recadrage de diagnostic et Tesseract. Sur le fromage amélioré, le modèle propose encore des chiffres ambigus ; le code les rejette et garde null. Aucun cas réel verifie complet disponible.
**Suite** : évaluer d'autres photos plus détaillées et la reconstruction géométrique sur des tableaux inclinés ; conserver la distinction entre statut juste, champs correctement lus et identité vérifiée. Voir docs/mesures_scanner.md, version 3.

## TP 16/11 — blocs 2 à 4 : mesure sans RAG, corpus, jeu d'évaluation (17/11/2026)
**Fait** : 10 questions hors catalogue mesurées (5/10 conformes, toutes des refus) ; corpus = 5 012 fiches générées (`src/corpus/fiches.py`, « non renseigné » jamais 0, 3 tests) + documents Nutri-Score ; 30 questions d'évaluation gelées et mesure de référence sans RAG : 23/30 conformes au contrat, 18/30 au comportement attendu.
**Problème** : questions du bloc 2 réécrites faute du fichier formateur ; filtre médical trop large (bloque les repères PNNS) ; licence mangerbouger.fr = lien seulement, donc pas de PNNS dans le corpus ; réponses attendues `connaissance` encore à revérifier à la main.
**Suite** : faire confirmer les licences et les réponses attendues, puis RAG (mardi-mercredi) et remesure sur `eval/questions.csv` jeudi.

## TP 19 — Recherche dans les fiches (19/11/2026)

**Fait** — Les 5 012 fiches sont présentes dans Chroma. Les huit tests et les six contrôles d’installation passent. Hit@5 de 12/14, dont 8/8 sur les produits et 4/6 sur les comparaisons.
**Problème** — Sur E10, Prince chocolat manque dans le top 5. Sur E12, Lindt Excellence 85 % manque. Une seule des deux fiches attendues est retrouvée dans chaque cas.
**Suite** — Tester une recherche par produit pour les questions de comparaison et mesurer son effet sur le même jeu d’évaluation.

## TP 19 étapes 2-3 et TP 20 — documents découpés, réponses sourcées, évaluation mesurée (25/11/2026)

**Fait** — `decouper()` avec chevauchement (5 tests) ; 25 extraits des 2 documents autorisés (`nutriscore_spf`, `nutriscore_viepublique`) indexés dans la collection `fiches` (5 037 entrées, 28 tests au vert) ; `repondre_source()` avec citations [n] (qwen3:8b) ; mesure complète sur les 27 questions ayant des sources attendues (`src/eval/mesure.py`) : hit@5 = 17/27, MRR = 0.7222 (`resultats/tp20_avant.csv`) ; itération 1 « fiches des codes-barres cités en tête » (`src/rag/comparaison.py`) : hit@5 = 19/27, MRR = 0.7407, comparaisons 6/6 — E10 et E12 corrigés ; itération 2 k=10 : aucun effet (hit@10 = 17/27, MRR identique). Synthèse : `resultats/tp20_synthese.csv`.

**Problème** — E15–E20, E24, E25 restent sans hit : `doc:pnns_adultes` est hors corpus (licence mangerbouger.fr non confirmée par le formateur). À k=10, le top 10 HNSW n’est pas strictement un sur-ensemble du top 5 (E23 perd son hit).

**Suite** — faire confirmer la licence PNNS pour indexer les repères et remesurer ; brancher `repondre_source()` comme outil `repondre_source` du TP 21 (25/11) ; rejouer `python -m src.eval.mesure` après toute réindexation.

## 25 novembre 2026 — Mise en place des outils de développement

### Ce qui a été fait

La branche `Klement/CI/mettre_a_jour_les_outils` ajoute une configuration commune des dépendances et des outils de développement avec `uv`. Le fichier `pyproject.toml` fixe Python 3.12, déclare les dépendances du projet et les groupes d’outils de développement et de notebooks ; `uv.lock` enregistre les versions résolues et `requirements.txt` fournit un export compatible avec `pip`.

Ruff est configuré pour le code Python du dépôt, avec une longueur de ligne de 120 caractères et la cible Python 3.12. Le code de `src/` et les tests ont été reformatés avec Ruff. Une configuration pre-commit ajoute des vérifications Ruff et pytest avant les commits.

Un état des lieux du Kanban a également été ajouté dans `docs/etat-des-lieux-kanban-2026-11-25.md`, à partir des branches et documents disponibles dans le dépôt.

### Décisions et limites

La dépendance aux outils passe désormais par `uv` pour que l’installation et les commandes de développement utilisent l’environnement déclaré dans le projet. `requirements.txt` reste disponible pour les usages fondés sur `pip`.

Les hooks pytest sont configurés, mais leur exécution lors de cette mise à jour n’est pas consignée comme une validation. Le reformatage Ruff a été appliqué ; aucun résultat de tests ou de vérification Ruff n’est ajouté ici sans exécution vérifiée.

## 25 novembre 2026 — Pipeline de bout en bout TP13

- Les cinq étapes s'exécutent depuis une commande et partagent le nettoyé daté. Le journal JSONL trace les succès, les échecs et les durées.
- Le pipeline a traité un échantillon de 10 000 lignes et le fichier complet de 4 811 891 lignes. PostgreSQL et le Parquet partitionné comptent chacun 1 273 539 produits sur le jeu complet. L'export ML contient 461 698 lignes.
- Un clone local neuf a reproduit le flux sur l'échantillon. Sa suite de tests a révélé que le benchmark Windows utilisait `psutil` sans dépendance directe. Le paquet est désormais déclaré pour Windows.
- Après installation de la dépendance déclarée, les 149 tests passent dans ce clone, dont 12 nouveaux cas propres au pipeline TP13.
- Les commandes, durées et conventions du split sont consignées dans [le guide TP13](data/pipeline.md). Le retour de l'autre équipe reste à recueillir.

## Orchestration LangChain — TP 21 (25/11/2026)

**Fait** : `notebooks/tp21_langchain.ipynb` — agent LangChain/LangGraph (`create_agent` + `InMemorySaver`, mémoire par `thread_id`), outil `chercher_produit` branché sur le catalogue du TP 18, outil `repondre_source` branché sur le RAG des TP 19-20 et outil `substituer` déclaré, scénarios multi-tours rejouables (« bon pour la santé ? → pourquoi ? → propose mieux → et en bio ? ») et boucle interactive, garde-fou déterministe `detecter_hors_perimetre` appelé avant chaque invoke (refus persisté via `update_state` sans appel au LLM), `system_prompt` renforcé (périmètre nutrition, refus hors sujet et médical), journalisation active : `poser_question` écrit une ligne JSONL par échange (horodatage, question, outils + arguments + résultats, réponse, latence, tokens, refus) dans `resultats/journal_tp21/conversation_<thread_id>.jsonl` — un fichier par conversation.

**Problème** : `substituer` renvoie `non_disponible` tant que le moteur du TP16, fusionné dans `develop` le 17/12/2026, reste à raccorder. `repondre_source` renvoie `non_disponible` si l’appel au RAG échoue. Le filtre déterministe couvre les demandes médicales. Le prompt gère le hors-sujet général. Une réponse hallucinée à une question sur le sport a été observée avant le renforcement du prompt.

**Suite** : raccorder `substituer` au moteur du TP16, puis rejouer les scénarios multi-tours, dont « propose mieux » et « et en bio ? ». Rejouer aussi le scénario hors sujet sur le sport. Consigner les retours de la revue croisée de 10 minutes dans les issues.

## 26 novembre 2026 — Classification du Nutri-Score (TP14)

Sur l’échantillon Open Food Facts et le split figé du TP13, la forêt aléatoire pondérée atteint un F1 macro de 0,85860 en validation croisée et de 0,85775 sur le test. L’expérience de fuite confirme que le score numérique doit être exclu des entrées. Les erreurs de test documentent des hypothèses liées à la qualité des fiches, au référentiel et au périmètre des produits.

## 9 décembre 2026 — TP16, segmentation et substitution

- Fait : six profils nommés sur l’échantillon Open Food Facts (ODbL), moteur de substitution et quatre tests réussis, revue assistée de 60 suggestions sur 20 produits.
- Décidé : retenir six groupes pour la lecture du catalogue et un seuil de distance de 3,698. Prioriser l’examen des sous-catégories trop larges après 22 suggestions notées 0.
- À confirmer : comparer les annotations fondées sur les intitulés avec la revue indépendante du binôme et vérifier les produits ambigus.
