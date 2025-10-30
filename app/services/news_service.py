"""
Service pour rechercher des actualités via Mediastack API.
"""
from __future__ import annotations
import httpx
from app.config.settings import get_settings
from app.models.schemas import NewsArticle
from app.utils.logger import logger
from app.utils.constants import ERROR_MESSAGES
from fastapi import HTTPException

settings = get_settings()


async def search_news(name: str, date: str) -> list[NewsArticle]:
    """
    Cherche les actualités du jour pour une personnalité via Mediastack API.
    
    Args:
        name: Nom de la personnalité politique
        date: Date au format YYYY-MM-DD
        
    Returns:
        Liste d'articles de presse
        
    Raises:
        HTTPException: Si erreur API ou configuration manquante
    """
    
    if not settings.mediastack_api_key:
        logger.error("⚠️  Clé Mediastack manquante")
        raise HTTPException(
            status_code=500,
            detail=ERROR_MESSAGES["mediastack_missing"]
        )
    
    try:
        async with httpx.AsyncClient(timeout=settings.news_timeout) as client:
            # Paramètres de recherche
            params = {
                'access_key': settings.mediastack_api_key,
                'keywords': name,
                'languages': 'fr',
                'countries': 'fr',
                'date': date,
                'sort': 'published_desc',
                'limit': 10
            }
            
            logger.info(f"🔍 Recherche Mediastack pour '{name}' le {date}...")
            
            response = await client.get(
                settings.mediastack_base_url,
                params=params
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('data') and len(data['data']) > 0:
                    articles = [
                        NewsArticle(
                            title=article.get('title', ''),
                            description=article.get('description', ''),
                            url=article.get('url', ''),
                            source=article.get('source', ''),
                            published_at=article.get('published_at', '')
                        )
                        for article in data['data']
                    ]
                    
                    logger.info(f"✅ {len(articles)} article(s) trouvé(s)")
                    return articles
                else:
                    logger.info(f"ℹ️  Aucun article trouvé pour {name} le {date}")
                    return []
            
            elif response.status_code == 401:
                logger.error("❌ Clé API Mediastack invalide")
                raise HTTPException(
                    status_code=500,
                    detail=ERROR_MESSAGES["mediastack_invalid"]
                )
            elif response.status_code == 429:
                logger.error("❌ Limite d'appels Mediastack atteinte")
                raise HTTPException(
                    status_code=429,
                    detail=ERROR_MESSAGES["mediastack_limit"]
                )
            else:
                logger.error(f"❌ Erreur Mediastack: {response.status_code}")
                return []
                
    except httpx.TimeoutException:
        logger.error("⏱️  Timeout lors de l'appel à Mediastack")
        raise HTTPException(
            status_code=504,
            detail=ERROR_MESSAGES["timeout"]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erreur lors de la recherche de news: {e}")
        return []