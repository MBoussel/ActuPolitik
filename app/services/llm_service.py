"""
Service pour générer des résumés avec OpenRouter (LLM).
"""

import httpx
from app.config.settings import get_settings
from app.models.schemas import NewsArticle
from app.utils.logger import logger
from app.utils.constants import ERROR_MESSAGES
from fastapi import HTTPException

settings = get_settings()


async def generate_summary(name: str, news_data: list[NewsArticle]) -> str:
    """
    Utilise OpenRouter (LLM) pour générer un résumé des actualités.
    
    Args:
        name: Nom de la personnalité politique
        news_data: Liste des articles de presse
        
    Returns:
        Résumé textuel de l'actualité
        
    Raises:
        HTTPException: Si erreur lors de la génération
    """
    
    if not news_data or len(news_data) == 0:
        return ERROR_MESSAGES["no_news"].format(name=name)
    
    # Construire le contexte pour le LLM
    context = f"Voici les actualités du jour concernant {name}:\n\n"
    
    for i, article in enumerate(news_data[:5], 1):  # Max 5 articles
        context += f"Article {i} ({article.source}):\n"
        context += f"Titre: {article.title}\n"
        if article.description:
            context += f"Description: {article.description}\n"
        context += "\n"
    
    try:
        async with httpx.AsyncClient(timeout=settings.llm_timeout) as client:
            logger.info(f"🤖 Génération du résumé avec le LLM...")
            
            response = await client.post(
                settings.openrouter_base_url,
                headers={
                    "Authorization": f"Bearer {settings.openrouter_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": settings.openrouter_model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "Tu es un assistant qui résume l'actualité politique française de manière concise, factuelle et en français. Tu dois produire un résumé cohérent et fluide, pas une simple liste."
                        },
                        {
                            "role": "user",
                            "content": f"{context}\n\nRésume en un paragraphe fluide (4-6 phrases) l'actualité du jour concernant {name}. Sois factuel, concis et écris en bon français. Ne mentionne pas les numéros d'articles ni les sources, produis un texte naturel."
                        }
                    ],
                    "max_tokens": 400,
                    "temperature": 0.7
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                summary = result['choices'][0]['message']['content'].strip()
                logger.info(f"✅ Résumé généré ({len(summary)} caractères)")
                return summary
            else:
                error_data = response.json() if response.text else {}
                logger.error(f"❌ Erreur OpenRouter: {response.status_code}")
                logger.error(f"Détails: {error_data}")
                raise HTTPException(
                    status_code=500,
                    detail=ERROR_MESSAGES["llm_error"]
                )
                
    except httpx.TimeoutException:
        logger.error("⏱️  Timeout lors de l'appel au LLM")
        raise HTTPException(
            status_code=504,
            detail=ERROR_MESSAGES["timeout"]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erreur LLM: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"{ERROR_MESSAGES['llm_error']}: {str(e)}"
        )