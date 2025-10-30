"""
Routes de l'API.
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime

from app.models.schemas import (
    SummaryRequest,
    SummaryResponse,
    HealthResponse
)
from app.services.politician_service import is_political_figure
from app.services.news_service import search_news
from app.services.llm_service import generate_summary
from app.utils.logger import logger
from app.utils.constants import ERROR_MESSAGES

router = APIRouter()


@router.get("/", tags=["Root"])
def root():
    """Route d'accueil."""
    return {
        "message": "Bienvenue sur l'API ActuPolitik",
        "docs": "/docs",
        "health": "/health",
        "version": "1.0.0"
    }


@router.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check():
    """Health check de l'API."""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0"
    )


@router.post("/api/summary", response_model=SummaryResponse, tags=["Summary"])
async def create_summary(request: SummaryRequest):
    """
    Génère un résumé de l'actualité du jour pour une personnalité politique.
    
    Cette route effectue 3 étapes :
    1. Vérifie que c'est une personnalité politique française
    2. Recherche les actualités du jour via Mediastack
    3. Génère un résumé intelligent avec un LLM
    
    Args:
        request: Contient le nom de la personnalité
        
    Returns:
        Résumé, sources et métadonnées
        
    Raises:
        HTTPException 400: Si ce n'est pas une personnalité politique
        HTTPException 500: En cas d'erreur serveur
        HTTPException 504: En cas de timeout
    """
    
    name = request.name
    today = datetime.now().strftime("%Y-%m-%d")
    
    logger.info(f"\n{'='*60}")
    logger.info(f"📋 Nouvelle requête pour: {name}")
    logger.info(f"{'='*60}")
    
    try:
        # ÉTAPE 1 : Vérifier si c'est une personnalité politique
        logger.info(f"\n🔍 ÉTAPE 1: Vérification politique...")
        is_politician = await is_political_figure(name)
        
        if not is_politician:
            logger.warning(f"❌ {name} n'est pas reconnu comme personnalité politique")
            raise HTTPException(
                status_code=400,
                detail=ERROR_MESSAGES["not_political"].format(name=name)
            )
        
        logger.info(f"✅ {name} est une personnalité politique")
        
        # ÉTAPE 2 : Chercher les actualités du jour
        logger.info(f"\n📰 ÉTAPE 2: Recherche des actualités...")
        news_articles = await search_news(name, today)
        
        # ÉTAPE 3 : Générer le résumé avec le LLM
        logger.info(f"\n🤖 ÉTAPE 3: Génération du résumé...")
        summary = await generate_summary(name, news_articles)
        
        # Préparer la réponse
        sources = [article.url for article in news_articles if article.url]
        
        logger.info(f"\n✅ SUCCÈS: Résumé généré pour {name}")
        logger.info(f"{'='*60}\n")
        
        return SummaryResponse(
            summary=summary,
            sources=sources,
            date=today,
            articles_count=len(news_articles)
        )
        
    except HTTPException:
        # Re-lever les HTTPException (400, 404, etc.)
        raise
        
    except Exception as e:
        # Capturer toutes les autres erreurs
        logger.error(f"\n❌ ERREUR INATTENDUE: {type(e).__name__}")
        logger.error(f"Message: {str(e)}")
        logger.error(f"{'='*60}\n")
        
        raise HTTPException(
            status_code=500,
            detail=f"Erreur interne du serveur: {str(e)}"
        )