"""Contrôle qualité bloquant du modèle Nutri-Score (TP 26).

Lit `models/metriques.json` produit par `src/ml/entrainer.py`.
Sort avec le code 1 (la CI échoue) si le F1 macro passe sous le seuil :
    uv run python -m src.ml.controle_qualite
"""

import json
import sys
from pathlib import Path

METRIQUES = Path(__file__).resolve().parents[2] / "models/metriques.json"

# Référence mesurée le 17/12/2026 sur le Parquet figé : F1 macro = 0.8577.
# Marge de 0.02 pour tolérer de petites variations (version de scikit-learn, machine).
SEUIL_F1 = 0.84


def main() -> None:
    metriques = json.loads(METRIQUES.read_text(encoding="utf-8"))
    f1 = metriques["f1_macro"]
    if f1 < SEUIL_F1:
        print(f"ÉCHEC : F1 macro {f1} < seuil {SEUIL_F1}")
        sys.exit(1)
    print(f"OK : F1 macro {f1} >= seuil {SEUIL_F1}")


if __name__ == "__main__":
    main()
