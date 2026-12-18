"""Entraînement du modèle Nutri-Score rejouable par la CI (TP 26).

Reprend la logique du notebook `notebooks/tp23_validation_api.ipynb`, sans Jupyter :
    uv run python -m src.ml.entrainer

Entrée : le Parquet figé `data/parquet/nutriscope_ml_sample.parquet` (split train/test du TP 14).
Il reste hors Git : la CI le télécharge depuis la release GitHub `data-v1`.
Sorties : `models/model.joblib` et `models/metriques.json` (lu par `src/ml/controle_qualite.py`).
"""

import hashlib
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import f1_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from src.ml.pretraitement import CATEGORICAL_FEATURES, FEATURES, NUMERIC_FEATURES, ajouter_ecart_energie

RACINE = Path(__file__).resolve().parents[2]
PARQUET = RACINE / "data/parquet/nutriscope_ml_sample.parquet"
# Empreinte de la version identifiée du Parquet : si le fichier change, l'entraînement s'arrête.
EMPREINTE_PARQUET = "342bce6908795ee77ee373047d4e2fa20d83f7181ab8ea119e5e37093d11640d"
MODELE = RACINE / "models/model.joblib"
METRIQUES = RACINE / "models/metriques.json"

TARGET = "nutriscore_grade"
GRADES = list("abcde")


def calculer_empreinte(chemin: Path) -> str:
    """Renvoie l'empreinte SHA-256 d'un fichier."""
    return hashlib.sha256(chemin.read_bytes()).hexdigest()


def creer_modele() -> Pipeline:
    """Construit le pipeline de référence du TP 14 (forêt aléatoire équilibrée)."""
    prepare = ColumnTransformer([
        ("num", Pipeline([
            ("imputer", SimpleImputer(strategy="median", add_indicator=True)),
            ("scaler", StandardScaler()),
        ]), [*NUMERIC_FEATURES, "ecart_energie_kcal_100g"]),
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=30), CATEGORICAL_FEATURES),
    ])
    return Pipeline([
        ("variables_derivees", FunctionTransformer(ajouter_ecart_energie)),
        ("preprocessor", prepare),
        ("model", RandomForestClassifier(n_estimators=100, random_state=42, class_weight="balanced", n_jobs=-1)),
    ])


def main() -> None:
    # 1. Vérifier qu'on entraîne bien sur la version attendue des données
    empreinte = calculer_empreinte(PARQUET)
    if empreinte != EMPREINTE_PARQUET:
        raise ValueError(f"Le Parquet a changé (SHA-256 {empreinte}). Mettre à jour EMPREINTE_PARQUET si c'est voulu.")

    # 2. Lire le split figé train / test
    df = pd.read_parquet(PARQUET)
    train = df[df["split"] == "train"]
    test = df[df["split"] == "test"]

    # 3. Entraîner sur le train, mesurer le F1 macro sur le test
    modele = creer_modele()
    modele.fit(train[FEATURES], train[TARGET])
    prediction = modele.predict(test[FEATURES])
    f1 = f1_score(test[TARGET], prediction, labels=GRADES, average="macro")

    # 4. Écrire le modèle et les métriques
    MODELE.parent.mkdir(exist_ok=True)
    joblib.dump(modele, MODELE, compress=3)
    metriques = {
        "f1_macro": round(f1, 4),
        "parquet_sha256": empreinte,
        "nb_train": len(train),
        "nb_test": len(test),
    }
    METRIQUES.write_text(json.dumps(metriques, indent=2), encoding="utf-8")
    print(json.dumps(metriques, indent=2))


if __name__ == "__main__":
    main()
