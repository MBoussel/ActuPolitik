"""
Point d'entrée principal de l'application FastAPI.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import get_settings
from app.api.routes import router
from app.utils.logger import logger

# Charger la configuration
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gestion du cycle de vie de l'application.
    Code exécuté au démarrage et à l'arrêt.
    """
    # STARTUP
    logger.info("🚀 Démarrage de l'API ActuPolitik...")
    logger.info(f"📝 Environment: {settings.environment}")
    logger.info(f"🔑 OpenRouter configuré: {'✅' if settings.openrouter_api_key else '❌'}")
    logger.info(f"🔑 Mediastack configuré: {'✅' if settings.mediastack_api_key else '❌'}")
    logger.info("✅ API prête à recevoir des requêtes\n")
    
    yield  # L'application tourne ici
    
    # SHUTDOWN
    logger.info("\n👋 Arrêt de l'API ActuPolitik...")


# Créer l'application FastAPI avec lifespan
app = FastAPI(
    title="ActuPolitik API",
    description="""
    API pour générer des résumés d'actualité politique quotidienne.
    
    ## Fonctionnalités
    
    * **Validation politique** : Vérifie que la personne recherchée est bien une personnalité politique française
    * **Recherche d'actualités** : Utilise Mediastack pour récupérer les news du jour en français
    * **Résumé intelligent** : Génère un résumé concis et fluide avec un LLM (OpenRouter)
    
    ## Workflow
    
    1. L'utilisateur envoie un nom de personnalité politique
    2. Le système valide qu'il s'agit bien d'une figure politique
    3. Recherche des actualités françaises du jour
    4. Génère un résumé cohérent et factuel
    5. Retourne le résumé avec les sources
    
    ## Architecture
    
    - **FastAPI** : Framework web moderne et performant
    - **Pydantic** : Validation automatique des données
    - **Async/Await** : Appels API non-bloquants
    - **Services modulaires** : Code organisé et maintenable
    
    ## Endpoints principaux
    
    - `GET /` : Informations sur l'API
    - `GET /health` : Health check
    - `POST /api/summary` : Générer un résumé d'actualité
    """,
    version="1.0.0",
    contact={
        "name": "ActuPolitik Team",
    },
    license_info={
        "name": "MIT",
    },
    lifespan=lifespan  
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclure les routes
app.include_router(router)


# Pour lancer directement avec python
if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"🌐 Lancement du serveur sur {settings.host}:{settings.port}")
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
        log_level="info"
    )