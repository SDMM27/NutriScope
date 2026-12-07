# Guide d'utilisation — application NutriScope

NutriScope vous aide à comprendre la qualité nutritionnelle d'un produit alimentaire et à trouver une alternative plus saine.

## Lancer l'application

Dans deux terminaux, à la racine du projet :

```
uvicorn src.api.main:app            # 1. l'API (http://127.0.0.1:8000)
streamlit run src/app/app.py        # 2. l'application (s'ouvre dans le navigateur)
```

Si l'API tourne à une autre adresse, définissez la variable d'environnement `NUTRISCOPE_API_URL` avant de lancer l'application.

## Onglet « Produit »

1. **Par code-barres** : tapez les chiffres inscrits sous le code-barres (8 à 14 chiffres, par exemple `3017620422003`), puis cliquez sur **Afficher le produit**.
2. **Par nom** : tapez un nom (par exemple « pâte à tartiner »), cliquez sur **Rechercher**, puis choisissez un produit dans la liste.
3. La fiche affiche :
   - le **Nutri-Score** (A, le meilleur, à E) ;
   - **Pourquoi ce score ?** : les valeurs pour 100 g. Le sucre, les graisses saturées et le sel font baisser la note ; les fibres et les protéines la font remonter. « Non renseigné » signifie que la donnée manque dans le catalogue ;
   - le **score prédit** par notre modèle, avec son niveau de confiance ;
   - les **alternatives plus saines**. Cliquez sur **Voir** pour ouvrir leur fiche.

## Onglet « Assistant »

Posez une question en français dans la zone en bas (par exemple « Le Nutella est-il riche en sucre ? »). L'assistant répond à partir du catalogue et cite ses sources. **Une réponse peut prendre jusqu'à deux minutes** : un indicateur « L'assistant réfléchit… » reste affiché pendant ce temps.

## Messages possibles

| Message | Signification | Que faire |
|---|---|---|
| Produit introuvable dans le catalogue | le code n'est pas dans notre base | vérifier les chiffres, ou chercher par nom |
| Un code-barres contient 8 à 14 chiffres | saisie incorrecte | corriger la saisie |
| Impossible de joindre l'API | l'API n'est pas lancée | lancer `uvicorn` (étape 1) |
| L'API n'a pas répondu en … s | réponse trop lente (souvent l'assistant) | réessayer |
| Pas encore disponible | la fonctionnalité n'est pas encore branchée dans l'API | utiliser les autres fonctions |

Les données proviennent d'Open Food Facts (licence ODbL). Les informations sont données à titre indicatif et ne remplacent pas l'avis d'un professionnel de santé.
