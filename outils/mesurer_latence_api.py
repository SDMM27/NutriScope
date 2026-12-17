"""Mesure la latence de chaque route de l'API NutriScope (TP 23, point 5).

Usage (le serveur doit tourner, et Ollama aussi pour /assistant) :
    python -m outils.mesurer_latence_api

Protocole :
- de vraies requêtes HTTP vers le serveur uvicorn : on mesure ce que l'appli vivra ;
- chaque route est appelée plusieurs fois : on retient la médiane, le p95 et le max ;
- un appel de chauffe à l'assistant, non compté : il paie le chargement du modèle par Ollama.
"""
import statistics
import time

import httpx

URL = "http://127.0.0.1:8000"
NUTELLA = "3017620422003"
QUESTIONS = [
    "Quel est le Nutri-Score du Nutella ?",
    "Le Nutella est-il riche en sucre ?",
    "Combien de protéines dans le Nutella ?",
    "Quel est le Nutri-Score du produit 3017620422003 ?",
    "Le Nutella contient-il beaucoup de sel ?",
]


def chronometrer(requete):
    """Durée en secondes d'une requête (une fonction sans argument)."""
    debut = time.perf_counter()
    reponse = requete()
    duree = time.perf_counter() - debut
    reponse.raise_for_status()  # une erreur (404, 503…) ne doit pas passer pour une mesure valide
    return duree


def resumer(route, durees):
    """Une ligne du tableau : médiane, p95 et max, en millisecondes."""
    p95 = statistics.quantiles(durees, n=20, method="inclusive")[18]  # 19 coupures, la 19e = 95 %
    return f"| {route} | {len(durees)} | {statistics.median(durees) * 1000:.0f} | {p95 * 1000:.0f} | {max(durees) * 1000:.0f} |"


def main():
    # timeout=None : httpx coupe à 5 s par défaut, l'assistant dépasserait.
    client = httpx.Client(base_url=URL, timeout=None)

    lignes = []

    produit = [chronometrer(lambda: client.get(f"/produits/{NUTELLA}")) for _ in range(50)]
    lignes.append(resumer("GET /produits/{code}", produit))

    chauffe = chronometrer(lambda: client.post("/assistant", json={"question": QUESTIONS[0]}))
    print(f"Chauffe de l'assistant (non comptée) : {chauffe:.1f} s")

    assistant = [chronometrer(lambda q=q: client.post("/assistant", json={"question": q})) for q in QUESTIONS]
    lignes.append(resumer("POST /assistant", assistant))

    print("| Route | n | médiane (ms) | p95 (ms) | max (ms) |")
    print("|---|---|---|---|---|")
    for ligne in lignes:
        print(ligne)


if __name__ == "__main__":
    main()
