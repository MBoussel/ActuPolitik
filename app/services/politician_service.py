"""
Service pour vérifier si une personne est une personnalité politique.
Utilise uniquement le LLM pour plus de flexibilité et d'intelligence.
"""

from __future__ import annotations

import httpx
from app.config.settings import get_settings
from app.utils.logger import logger

settings = get_settings()


async def is_political_figure(name: str) -> bool:
    """
    Vérifie si le nom correspond à une personnalité politique française.
    
    Équilibre entre :
    - Accepter les politiciens locaux peu connus
    - Rejeter les personnes lambda
    
    Args:
        name: Nom de la personne à vérifier
        
    Returns:
        True si c'est une personnalité politique, False sinon
    """
    
    logger.info(f"🤔 Vérification : '{name}' est-il une personnalité politique ?")
    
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
                            "role": "system",
                            "content": "Tu es un expert qui identifie les personnalités politiques françaises. Tu dois être précis : accepter tous les vrais politiciens (même locaux), mais rejeter les personnes lambda."
                        },
                        {
                            "role": "user",
                            "content": f"""Est-ce que '{name}' est une personnalité politique française avec un mandat électif ou une fonction politique officielle ?

Réponds OUI si tu CONNAIS cette personne comme :
- Président, ministre, député, sénateur, député européen
- Maire d'une ville (petite ou grande)
- Conseiller régional, départemental, conseiller de Paris
- Chef de parti, porte-parole officiel d'un parti
- Candidat déclaré à une élection importante
- Ancien responsable politique encore actif

Réponds NON si :
- C'est un nom que tu ne reconnais PAS du tout
- C'est clairement une personne lambda (prénom + nom commun)
- C'est une célébrité mais PAS de la politique (sport, cinéma, business)
- C'est un nom manifestement inventé

⚠️ RÈGLE IMPORTANTE :
- Si tu CONNAIS la personne comme politicien → OUI
- Si tu ne connais PAS du tout ce nom → NON
- Si tu hésites car le nom ressemble à un élu mais tu n'es pas sûr → OUI

Exemples :
- "Emmanuel Macron" → OUI (connu)
- "Arnaud Deslandes" → OUI (maire de Lille)
- "Jean Dupont" → NON (nom générique)
- "Kylian Mbappé" → NON (sportif)
- "Ton Nom Prénom" → NON (inconnu)

Réponds UNIQUEMENT 'OUI' ou 'NON'."""
                        }
                    ],
                    "max_tokens": 10,
                    "temperature": 0.2
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                answer = result['choices'][0]['message']['content'].lower().strip()
                
                is_politician = 'oui' in answer or 'yes' in answer
                
                emoji = "✅" if is_politician else "❌"
                logger.info(f"{emoji} LLM dit: '{answer}' → Résultat: {is_politician}")
                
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