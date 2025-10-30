"""
Schémas Pydantic pour la validation des données.
"""

from pydantic import BaseModel, Field, field_validator
from typing import List


class SummaryRequest(BaseModel):
    """Requête pour générer un résumé."""
    
    name: str = Field(
        description="Nom de la personnalité politique",
        examples=["Emmanuel Macron"]
    )
    
    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Le nom ne peut pas être vide")
        return v.strip()
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Emmanuel Macron"
            }
        }


class NewsArticle(BaseModel):
    """Article de presse."""
    
    title: str
    description: str | None = None
    url: str
    source: str
    published_at: str


class SummaryResponse(BaseModel):
    """Réponse contenant le résumé."""
    
    summary: str = Field(description="Résumé de l'actualité du jour")
    sources: List[str] = Field(default_factory=list, description="URLs des articles sources")
    date: str = Field(description="Date de l'actualité (YYYY-MM-DD)")
    articles_count: int = Field(default=0, description="Nombre d'articles trouvés")
    
    class Config:
        json_schema_extra = {
            "example": {
                "summary": "Emmanuel Macron a déclaré aujourd'hui...",
                "sources": [
                    "https://www.lemonde.fr/...",
                    "https://www.lefigaro.fr/..."
                ],
                "date": "2025-10-30",
                "articles_count": 5
            }
        }


class HealthResponse(BaseModel):
    """Réponse du health check."""
    
    status: str
    timestamp: str
    version: str = "1.0.0"