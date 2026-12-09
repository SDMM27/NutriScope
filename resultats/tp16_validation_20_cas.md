# TP 16 — Validation des 20 cas

Pré-annotation assistée par IA, relue et validée par Sacha (1 correction : cas 3, s2 et s3 passées de 1 à 0).
Notes : 2 = pertinente, 1 = acceptable mais discutable, 0 = inutilisable.

## Cas 1 — Houmous (Nutri-Score C)
Sous-rayon : `dressings-and-sauces`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Obela Hummus Sonnengetrocknete Tomaten | A | 0.16 | ✅ 2 |
| s2 | Houmous ras el hanout | A | 0.18 | ✅ 2 |
| s3 | Houmous aux pois chiches et sésame | A | 0.19 | ✅ 2 |

> Trois houmous mieux notés : remplacement direct.

## Cas 2 — 20 pains au lait au levain (Nutri-Score D)
Sous-rayon : `pastries`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | pao de keite | A | 0.78 | 🟡 1 |
| s2 | 4 baguettes viennoises complètes | A | 0.88 | ✅ 2 |
| s3 | 4 Baguettes viennoises complètes sans sucres ajoutés 340g | A | 0.88 | ✅ 2 |

> Baguettes viennoises complètes : même usage. « pao de keite » : pain peu connu, usage incertain.

## Cas 3 — 12 macarons (Nutri-Score E)
Sous-rayon : `biscuits-and-cakes`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Ryvita Fruit Crunch Crisp Bread 200G | A | 1.84 | ❌ 0 |
| s2 | Chiche petit croc'original goût caramel | A | 1.88 | ❌ 0 |
| s3 | P’tit croc orange pavot | A | 1.9 | ❌ 0 |

> Aucun macaron : pain croustillant et snacks de pois chiche. Sous-rayon biscuits-and-cakes trop large.

## Cas 4 — Boisson à l'eau minérale naturelle aromatisée (Nutri-Score C)
Sous-rayon : `sweetened-beverages`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Limonade | A | 0.28 | 🟡 1 |
| s2 | Eau de coco brique de 1l | B | 0.06 | 🟡 1 |
| s3 | Synergy Organic Kombucha Cosmic Cranberry | B | 0.07 | 🟡 1 |

> Boissons comparables mais goûts différents (limonade, eau de coco, kombucha).

## Cas 5 — Mini Tranches de Truite Fumée (Nutri-Score D)
Sous-rayon : `fish-and-seafood`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Queues  de crevettes | A | 0.79 | ❌ 0 |
| s2 | Filets de thon au citron | A | 0.79 | 🟡 1 |
| s3 | Truite fumée élevée France | A | 0.8 | ✅ 2 |

> Truite fumée : remplacement direct. Crevettes : autre produit et autre usage.

## Cas 6 — 4 meringues torsadees a la vanille barquette filmee (Nutri-Score E)
Sous-rayon : `biscuits-and-cakes`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Enka barre de fruits Rhubarbe et fraise | C | 1.74 | ❌ 0 |
| s2 | Barre de fruits rhubarbe et fraise | C | 1.74 | ❌ 0 |
| s3 | [n. a!] Nature Addicts Fruit Sticks | C | 1.76 | ❌ 0 |

> Barres de fruits à la place de meringues : usage différent. Sous-rayon trop large.

## Cas 7 — Croibleu Framboise/Mûre (Nutri-Score E)
Sous-rayon : `sweets`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Fibres & stévia | A | 3.2 | ❌ 0 |
| s2 | barbe a papa | A | 3.21 | ❌ 0 |
| s3 | Nuage barbe à papa | A | 3.21 | ❌ 0 |

> Bonbons remplacés par édulcorant et barbe à papa. Barbe à papa notée A : donnée suspecte.

## Cas 8 — Loukoum (Nutri-Score E)
Sous-rayon : `sweets`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Confiture Artisanale de Cerises Noires | B | 3.0 | ❌ 0 |
| s2 | Confiture artisanale citron | B | 3.33 | ❌ 0 |
| s3 | Framboises | B | 3.37 | ❌ 0 |

> Loukoum remplacé par confitures et framboises : rayon sweets trop large.

## Cas 9 — Bio organic ice tea Lemon (Nutri-Score D · bio)
Sous-rayon : `teas-and-herbal-teas-and-coffees`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Verveine au Jus de Cerise Griotte | B | 0.18 | 🟡 1 |
| s2 | Organic black tea forest fruit | B | 0.28 | 🟡 1 |
| s3 | Infusion pectoral | B | 0.31 | ❌ 0 |

> Source bio. Infusions et thé au lieu d'un thé glacé prêt à boire. Infusion pectorale : usage médicinal.

## Cas 10 — Mont d’or (Nutri-Score D)
Sous-rayon : `cheese`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Carre d'aurillac | A | 1.79 | ✅ 2 |
| s2 | Délice de Dieulefit, fromage de chèvre | A | 1.92 | 🟡 1 |
| s3 | Hempfu | A | 1.97 | ❌ 0 |

> Carré d'Aurillac : fromage à pâte molle proche. Hempfu (tofu de chanvre) n'est pas un fromage.

## Cas 11 — Noisettes choco lait (Nutri-Score E)
Sous-rayon : `sweets`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Turron imperial de almendra | A | 2.98 | 🟡 1 |
| s2 | Pâte à tartiner praliné noisette | A | 3.05 | ❌ 0 |
| s3 | El Almendro Turron Duro Sin Azúcares Añadidos | A | 3.07 | 🟡 1 |

> Touron : confiserie aux fruits secs, proche. Pâte à tartiner : autre usage.

## Cas 12 — Fraise (Nutri-Score D)
Sous-rayon : `fruits`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Pulpe sucree passion briq | A | 0.57 | 🟡 1 |
| s2 | La compote framboises épépinées | A | 0.67 | 🟡 1 |
| s3 | Purée de framboise | A | 0.7 | ✅ 2 |

> Produit source ambigu (« Fraise » noté D, sans doute fruits au sirop). Purée de framboise la plus proche.

## Cas 13 — Sushi 12 pièces (Nutri-Score D)
Sous-rayon : `one-dish-meals`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Tofu & Vegetable Gyoza Dumplings | A | 0.42 | 🟡 1 |
| s2 | Gyoza with vegetables | A | 0.47 | 🟡 1 |
| s3 | Gusto Pronto Couscous Con Verdure | A | 0.49 | ❌ 0 |

> Gyozas : plat asiatique comparable. Couscous aux légumes : autre type de plat.

## Cas 14 — Assorted Straws soft candy (Nutri-Score E)
Sous-rayon : `sweets`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Halva Chocolat | A | 2.5 | ❌ 0 |
| s2 | barbe a papa | A | 2.58 | ❌ 0 |
| s3 | Nuage barbe à papa | A | 2.58 | ❌ 0 |

> Bonbons remplacés par halva et barbe à papa : aucun remplacement crédible.

## Cas 15 — Bêtises de Cambrai (Nutri-Score E)
Sous-rayon : `sweets`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Fibres & stévia | A | 3.4 | ❌ 0 |
| s2 | barbe a papa | A | 3.43 | ❌ 0 |
| s3 | Nuage barbe à papa | A | 3.43 | ❌ 0 |

> Bêtises de Cambrai remplacées par édulcorant et barbe à papa : aucun remplacement crédible.

## Cas 16 — Croûtons tomates & basilic (Nutri-Score E)
Sous-rayon : `bread`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Pain au maïs | A | 1.08 | 🟡 1 |
| s2 | Petits pains grillés au blé complet sans sucres ajoutés | A | 1.15 | ✅ 2 |
| s3 | Fette biscottate integrali | A | 1.17 | ✅ 2 |

> Petits pains grillés et biscottes : même usage croustillant. Pain au maïs : moins proche.

## Cas 17 — Tarte au citron (Nutri-Score E)
Sous-rayon : `pizza-pies-and-quiches`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Pizza Napoletana Bufalina | A | 2.23 | ❌ 0 |
| s2 | Pizza base nature | A | 2.23 | ❌ 0 |
| s3 | Pizza Jambon / Fromage | A | 2.28 | ❌ 0 |

> Tarte au citron (dessert) remplacée par des pizzas : sous-rayon pizza-pies-and-quiches mélange sucré et salé.

## Cas 18 — Citronnade - Boisson rafraîchissante aux fruits et à l'eau de source (Nutri-Score C)
Sous-rayon : `sweetened-beverages`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Limonade | A | 0.11 | ✅ 2 |
| s2 | MINUTE MAID PIÑA SIN AZÚCARES AÑADIDOS | B | 0.01 | 🟡 1 |
| s3 | Sinalco Apfelschorle | B | 0.03 | 🟡 1 |

> Limonade : remplacement direct. Jus d'ananas et Apfelschorle : boissons proches, goût différent.

## Cas 19 — Saumon fumé (Nutri-Score D)
Sous-rayon : `fish-and-seafood`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Thon albacore au naturel | A | 0.77 | 🟡 1 |
| s2 | Thon  au Naturel - U | A | 0.78 | 🟡 1 |
| s3 | Thon fumé tranché | A | 0.78 | ✅ 2 |

> Thon fumé tranché : même usage que le saumon fumé. Thon au naturel : autre usage (conserve).

## Cas 20 — Chocolat extra noir spécial (Nutri-Score D)
Sous-rayon : `chocolate-products`

| | Suggestion | Nutri-Score | Distance | Note |
|---|---|---|---|---|
| s1 | Feves de Madagascar | C | 1.0 | 🟡 1 |
| s2 | Carrefour Classic' Chocolat Noir | C | 1.03 | ✅ 2 |
| s3 | Well Naturally No Added Sugar Rich Dark Chocolate | C | 1.12 | ✅ 2 |

> Deux chocolats noirs mieux notés : remplacement direct. Fèves de Madagascar : produit flou.
