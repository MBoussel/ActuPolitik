# ActuPolitik Backend

API FastAPI pour générer des résumés quotidiens de l'actualité politique française.

## Stack

- **FastAPI** + Uvicorn
- **Python 3.10+**
- **OpenRouter** (LLM pour validation et résumés)
- **Mediastack** (recherche d'actualités)
- **Pydantic** (validation)

## Installation
```bash
# Environnement virtuel
python3 -m venv venv
source venv/bin/activate

# Dépendances
pip install -r requirements.txt

# Configuration
cp .env.example .env
# Éditer .env avec vos clés API
```

## Lancer
```bash
uvicorn app.main:app --reload --port 8000
```

API : http://localhost:8000  
Documentation : http://localhost:8000/docs

## Architecture
```
app/
├── main.py                # Point d'entrée FastAPI
├── api/routes.py          # Endpoints
├── config/settings.py     # Configuration
├── models/schemas.py      # Modèles Pydantic
├── services/              # Logique métier
│   ├── politician_service.py
│   ├── news_service.py
│   └── llm_service.py
└── utils/                 # Constantes et logging
    ├── constants.py
    └── logger.py
```

## API

### POST /api/summary

Génère un résumé pour une personnalité politique.

**Request:**
```json
{
  "name": "Emmanuel Macron"
}
```

**Response:**
```json
{
  "summary": "Emmanuel Macron a annoncé...",
  "sources": ["https://...", "https://..."],
  "date": "2025-10-30",
  "articles_count": 5
}
```

**Erreurs:**
- `400` : Pas une personnalité politique
- `500` : Erreur serveur

## Choix techniques

**Validation politique via LLM** : Plutôt qu'une liste hardcodée, on utilise le LLM pour identifier intelligemment les personnalités politiques françaises. Plus flexible et pas de maintenance manuelle.

**Architecture modulaire** : Services séparés pour chaque responsabilité (validation, recherche, résumé). Facilite les tests et la maintenance.

**Configuration centralisée** : Toutes les variables d'environnement validées au démarrage avec messages d'erreur clairs.