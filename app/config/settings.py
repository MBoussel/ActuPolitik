"""
Configuration centralisée de l'application.
Charge les variables d'environnement et expose les settings.
"""

import os
from dotenv import load_dotenv
from functools import lru_cache

# Charger le .env au démarrage
load_dotenv()


class Settings:
    """Configuration de l'application."""
    
    openrouter_api_key: str
    mediastack_api_key: str
    environment: str
    host: str
    port: int
    cors_origins: list[str]
    
    def __init__(self):
        # Lire les variables
        openrouter_key = os.getenv('OPENROUTER_API_KEY')
        mediastack_key = os.getenv('MEDIASTACK_API_KEY')
        environment = os.getenv('ENVIRONMENT')
        host = os.getenv('HOST')
        port_str = os.getenv('PORT')
        cors_env = os.getenv('CORS_ORIGINS')
        
        # Valider AVANT d'assigner
        required_vars = {
            'OPENROUTER_API_KEY': openrouter_key,
            'MEDIASTACK_API_KEY': mediastack_key,
            'ENVIRONMENT': environment,
            'HOST': host,
            'PORT': port_str,
            'CORS_ORIGINS': cors_env,
        }
        
        missing = [name for name, value in required_vars.items() if not value]
        
        if missing:
            raise ValueError(
                f"\n❌ Variables d'environnement manquantes dans .env : {', '.join(missing)}\n"
                f"💡 Copiez .env.example vers .env et remplissez les valeurs.\n"
            )
        
        self.openrouter_api_key = openrouter_key  # type: ignore
        self.mediastack_api_key = mediastack_key  # type: ignore
        self.environment = environment  # type: ignore
        self.host = host  # type: ignore
        self.port = int(port_str)  # type: ignore
        self.cors_origins = [origin.strip() for origin in cors_env.split(',')]  # type: ignore
        
        # API Configuration
        self.openrouter_base_url = "https://openrouter.ai/api/v1/chat/completions"
        self.openrouter_model = "openai/gpt-4o-mini"
        self.mediastack_base_url = "http://api.mediastack.com/v1/news"
        
        # Timeouts
        self.llm_timeout = 30
        self.news_timeout = 15
        self.politician_check_timeout = 10


@lru_cache()
def get_settings() -> Settings:
    """
    Le cache permet de ne charger le .env qu'une seule fois.
    """
    return Settings()