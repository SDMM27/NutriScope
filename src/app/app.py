"""Application de démonstration NutriScope (TP 24).

Règle d'architecture : l'appli ne parle QU'À l'API (TP 23), jamais à la base ni au modèle.
Toutes les données passent donc par la fonction `appeler_api`.

Lancer (l'API doit tourner) :
    uvicorn src.api.main:app
    streamlit run src/app/app.py
L'adresse de l'API se change avec la variable d'environnement NUTRISCOPE_API_URL.
"""

import os
import re

import requests
import streamlit as st

API_URL = os.environ.get("NUTRISCOPE_API_URL", "http://127.0.0.1:8000")

# Délais maximum d'attente d'une réponse, en secondes.
DELAI_PRODUIT = 10
# L'API attend jusqu'à 60 s par tour de modèle ; une réponse mesurée prend 8 à 22 s.
# Au-delà de 2 min, on préfère afficher un message que faire attendre l'utilisateur.
DELAI_ASSISTANT = 130

NOMS_NUTRIMENTS = {
    "energy_kcal": "Énergie (kcal)",
    "fat": "Matières grasses (g)",
    "saturated_fat": "dont acides gras saturés (g)",
    "carbohydrates": "Glucides (g)",
    "sugars": "dont sucres (g)",
    "fiber": "Fibres (g)",
    "proteins": "Protéines (g)",
    "salt": "Sel (g)",
}

COULEURS_GRADE = {"a": "green", "b": "green", "c": "orange", "d": "red", "e": "red"}

MESSAGES_ERREUR = {
    404: "Produit introuvable dans le catalogue.",
    422: "Requête refusée par l'API : vérifiez le code-barres (8 à 14 chiffres).",
    501: "Cette fonctionnalité n'est pas encore disponible dans l'API.",
    503: "Le service est momentanément indisponible. Réessayez dans un instant.",
}


def appeler_api(methode, chemin, delai, **options):
    """Appelle l'API. Renvoie (données, None) si tout va bien, sinon (None, message d'erreur)."""
    try:
        reponse = requests.request(methode, API_URL + chemin, timeout=delai, **options)
    except requests.Timeout:
        return None, f"L'API n'a pas répondu en {delai} s. Réessayez dans un instant."
    except requests.ConnectionError:
        return None, f"Impossible de joindre l'API ({API_URL}). Est-elle lancée ?"

    if reponse.status_code == 200:
        return reponse.json(), None
    message = MESSAGES_ERREUR.get(reponse.status_code, f"Erreur inattendue de l'API (code {reponse.status_code}).")
    return None, message


def afficher_grade(titre, grade):
    """Affiche un Nutri-Score sous forme de pastille colorée."""
    if grade in COULEURS_GRADE:
        st.badge(f"{titre} : {grade.upper()}", color=COULEURS_GRADE[grade])
    else:
        st.badge(f"{titre} : inconnu", color="gray")


def afficher_fiche(code):
    """Fiche produit, score expliqué et alternatives, pour un code-barres."""
    with st.spinner("Chargement de la fiche produit…"):
        produit, erreur = appeler_api("GET", f"/produits/{code}", DELAI_PRODUIT)
    if erreur:
        st.error(erreur)
        return

    st.subheader(produit["name"] or "Produit sans nom")
    st.caption(f"Marque : {produit['brand'] or 'inconnue'} · Code-barres : {produit['code']}")
    afficher_grade("Nutri-Score", produit["nutriscore_grade"])

    # --- Score expliqué ---
    st.markdown("#### Pourquoi ce score ?")
    st.write(
        "Valeurs pour 100 g. Les sucres, les graisses saturées et le sel font baisser la note ; "
        "les fibres et les protéines la font remonter."
    )
    lignes = []
    for cle, libelle in NOMS_NUTRIMENTS.items():
        valeur = produit["nutrients"][cle]
        lignes.append({"Nutriment": libelle, "Pour 100 g": "non renseigné" if valeur is None else valeur})
    st.table(lignes)

    with st.spinner("Calcul du score prédit…"):
        score, erreur = appeler_api("GET", f"/produits/{code}/score", DELAI_PRODUIT)
    if erreur:
        st.info(f"Score prédit : {erreur}")
    else:
        afficher_grade("Score prédit par notre modèle", score["predicted_grade"])
        st.caption(f"Confiance du modèle : {score['confidence']:.0%}")

    # --- Alternatives ---
    st.markdown("#### Alternatives plus saines")
    with st.spinner("Recherche d'alternatives…"):
        resultat, erreur = appeler_api("GET", f"/produits/{code}/substituts", DELAI_PRODUIT, params={"limit": 5})
    if erreur:
        st.info(f"Alternatives : {erreur}")
    elif not resultat["substitutes"]:
        st.write("Aucune meilleure alternative trouvée dans le catalogue.")
    else:
        for substitut in resultat["substitutes"]:
            colonne_texte, colonne_bouton = st.columns([4, 1])
            grade = (substitut["nutriscore_grade"] or "?").upper()
            colonne_texte.write(
                f"**{substitut['name'] or 'Sans nom'}** ({substitut['brand'] or 'marque inconnue'}) "
                f"— Nutri-Score {grade}"
            )
            if colonne_bouton.button("Voir", key=f"voir_{substitut['code']}"):
                st.session_state.code = substitut["code"]
                st.rerun()


def onglet_produit():
    """Recherche par code-barres ou par nom, puis affichage de la fiche."""
    with st.form("recherche_code"):
        saisie = st.text_input("Code-barres", placeholder="3017620422003")
        if st.form_submit_button("Afficher le produit"):
            saisie = saisie.strip()
            if re.fullmatch(r"\d{8,14}", saisie):
                st.session_state.code = saisie
            else:
                st.warning("Un code-barres contient 8 à 14 chiffres.")

    with st.form("recherche_nom"):
        nom = st.text_input("Ou rechercher par nom", placeholder="pâte à tartiner")
        if st.form_submit_button("Rechercher") and nom.strip():
            with st.spinner("Recherche…"):
                trouves, erreur = appeler_api("GET", "/produits", DELAI_PRODUIT, params={"nom": nom.strip()})
            if erreur:
                st.info(f"Recherche par nom : {erreur}")
            else:
                st.session_state.resultats_nom = trouves

    # Résultats de la recherche par nom : un clic choisit le produit.
    for produit in st.session_state.get("resultats_nom", []):
        libelle = f"{produit['name'] or 'Sans nom'} — {produit['brand'] or 'marque inconnue'}"
        if st.button(libelle, key=f"nom_{produit['code']}"):
            st.session_state.code = produit["code"]
            st.session_state.resultats_nom = []
            st.rerun()

    if "code" in st.session_state:
        st.divider()
        afficher_fiche(st.session_state.code)


def onglet_assistant():
    """Discussion avec l'assistant, via POST /assistant."""
    st.caption("L'assistant répond à partir du catalogue. Une réponse peut prendre jusqu'à deux minutes.")
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["texte"])

    question = st.chat_input("Posez une question, par ex. : le Nutella est-il riche en sucre ?")
    if not question:
        return

    st.session_state.messages.append({"role": "user", "texte": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("L'assistant réfléchit…"):
            reponse, erreur = appeler_api("POST", "/assistant", DELAI_ASSISTANT, json={"question": question})
        if erreur:
            texte = f"⚠️ {erreur}"
        else:
            texte = reponse["answer"]
            if reponse["sources"]:
                texte += "\n\nSources : " + ", ".join(reponse["sources"])
        st.write(texte)
    st.session_state.messages.append({"role": "assistant", "texte": texte})


st.set_page_config(page_title="NutriScope", page_icon="🥗", layout="centered")
st.title("🥗 NutriScope")
st.write("Recherchez un produit pour comprendre son Nutri-Score et trouver une alternative plus saine.")

onglet1, onglet2 = st.tabs(["Produit", "Assistant"])
with onglet1:
    onglet_produit()
with onglet2:
    onglet_assistant()
