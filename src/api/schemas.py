"""Contrat de l'API : forme exacte des données en entrée et en sortie de chaque route.

Ces classes servent à deux choses :
- FastAPI vérifie que chaque réponse respecte bien ce format ;
- la doc Swagger (/docs) est générée à partir d'elles.
"""

from pydantic import BaseModel, Field

# ---------- GET /produits/{code} ----------


class Nutrients(BaseModel):
    """Valeurs pour 100 g. None quand la donnée manque dans la base."""

    energy_kcal: float | None = Field(default=None, examples=[539.0])
    proteins: float | None = Field(default=None, examples=[6.3])
    carbohydrates: float | None = Field(default=None, examples=[57.5])
    sugars: float | None = Field(default=None, examples=[56.3])
    fat: float | None = Field(default=None, examples=[30.9])
    saturated_fat: float | None = Field(default=None, examples=[10.6])
    fiber: float | None = Field(default=None, examples=[None])
    salt: float | None = Field(default=None, examples=[0.107])


class Product(BaseModel):
    code: str = Field(examples=["3017620422003"])
    name: str | None = Field(default=None, examples=["Nutella"])
    brand: str | None = Field(default=None, examples=["Ferrero"])
    nutriscore_grade: str | None = Field(
        default=None,
        description="a à e, ou 'unknown' / 'not-applicable' (valeurs de la base)",
        examples=["e"],
    )
    nutriscore_score: int | None = Field(default=None, examples=[26])
    completeness: float | None = Field(default=None, examples=[0.9])
    categories: list[str] = Field(default_factory=list, examples=[["en:spreads", "en:sweet-spreads"]])
    nutrients: Nutrients


# ---------- GET /produits/{code}/score ----------


class Score(BaseModel):
    code: str = Field(examples=["3017620422003"])
    predicted_grade: str = Field(description="Grade prédit par le modèle du TP 14 (a à e)", examples=["e"])
    confidence: float = Field(ge=0, le=1, description="Probabilité de la classe prédite", examples=[0.87])
    nutriscore_grade: str | None = Field(default=None, description="Grade présent dans la base", examples=["e"])


# ---------- GET /produits/{code}/substituts ----------


class Substitute(BaseModel):
    code: str = Field(examples=["3045320094084"])
    name: str | None = Field(default=None, examples=["Pâte à tartiner noisettes"])
    brand: str | None = Field(default=None, examples=["Bonne Maman"])
    nutriscore_grade: str | None = Field(default=None, examples=["d"])


class Substitutes(BaseModel):
    code: str = Field(examples=["3017620422003"])
    nutriscore_grade: str | None = Field(default=None, examples=["e"])
    substitutes: list[Substitute] = Field(description="Liste vide si aucune meilleure alternative")


# ---------- POST /assistant ----------


class AssistantQuestion(BaseModel):
    question: str = Field(min_length=1, max_length=500, examples=["Le Nutella est-il riche en sucre ?"])


class AssistantAnswer(BaseModel):
    answer: str = Field(examples=["Oui : 56,3 g de sucres pour 100 g."])
    sources: list[str] = Field(default_factory=list, examples=[["fiche produit 3017620422003"]])
    model: str = Field(examples=["mistral"])
