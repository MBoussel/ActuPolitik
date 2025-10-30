"""
Constantes de l'application.
Messages d'erreur centralisés et autres constantes.
"""

# Messages d'erreur centralisés
ERROR_MESSAGES = {
    # Validation politique
    "not_political": "'{name}' ne semble pas être une personnalité politique française.",
    
    # Actualités
    "no_news": "{name} n'a pas d'actualité aujourd'hui.",
    "mediastack_missing": "Configuration Mediastack manquante.",
    "mediastack_invalid": "Clé API Mediastack invalide.",
    "mediastack_limit": "Limite d'appels Mediastack atteinte. Réessayez plus tard.",
    
    # LLM
    "llm_error": "Erreur lors de la génération du résumé.",
    
    # Général
    "timeout": "Le service a mis trop de temps à répondre.",
}