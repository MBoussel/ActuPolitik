"""
Service pour vérifier si une personne est une personnalité politique.
"""

import httpx
from app.config.settings import get_settings
from app.utils.constants import FRENCH_POLITICIANS
from app.utils.logger import logger

settings = get_settings()


async def is_political_figure(name: str) -> bool:
    """
    Vérifie si le nom correspond à une personnalité politique française.
    
    Stratégie en 2 étapes :
    1. Check rapide dans la liste prédéfinie (rapide, gratuit)
    2. Si pas trouvé, demande au LLM (plus lent, coûte des tokens)
    
    Args:
        name: Nom de la personne à vérifier
        
    Returns:
        True si c'est une personnalité politique, False sinon
    """
    name_lower = name.lower()
    
    # Étape 1 : Check dans la liste prédéfinie
    for politician in FRENCH_POLITICIANS:
        if politician in name_lower or name_lower in politician:
            logger.info(f"✅ {name} trouvé dans la liste prédéfinie")
            return True
    
    # Étape 2 : Si pas trouvé, demander au LLM
    logger.info(f"🤔 {name} non trouvé dans la liste, vérification avec le LLM...")
    
    try:
        async with httpx.AsyncClient(timeout=settings.politician_check_timeout) as client:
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
                            "role": "user",
                            "content": f"Est-ce que '{name}' est une personnalité politique française active ? Réponds uniquement par 'oui' ou 'non', sans explication."
                        }
                    ],
                    "max_tokens": 10
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                answer = result['choices'][0]['message']['content'].lower().strip()
                is_politician = 'oui' in answer
                
                emoji = "✅" if is_politician else "❌"
                logger.info(f"{emoji} LLM dit: {answer}")
                
                return is_politician
            else:
                logger.warning(f"⚠️  Erreur LLM status {response.status_code}")
                return False
            
    except httpx.TimeoutException:
        logger.error("⏱️  Timeout lors de la vérification politique")
        return False
    except Exception as e:
        logger.error(f"❌ Erreur lors de la vérification politique: {e}")
        return False