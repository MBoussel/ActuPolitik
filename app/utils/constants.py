"""
Constantes de l'application.
"""

# Liste de personnalités politiques françaises pour validation rapide
FRENCH_POLITICIANS = [
    "emmanuel macron",
    "marine le pen",
    "jordan bardella",
    "jean-luc mélenchon",
    "édouard philippe",
    "valérie pécresse",
    "éric zemmour",
    "fabien roussel",
    "yannick jadot",
    "olivier faure",
    "manuel bompard",
    "mathilde panot",
    "bruno retailleau",
    "laurent wauquiez",
    "françois bayrou",
    "gabriel attal",
    "élisabeth borne",
    "gérald darmanin",
    "bruno le maire",
    "rachida dati",
    "eric ciotti",
    "françois hollande",
    "nicolas sarkozy",
    "ségolène royal",
    "jean castex",
    "christophe castaner",
    "marlène schiappa",
    "clément beaune",
    "aurore bergé",
    "damien abad",
    "Édouard Philippe"
]

# Messages d'erreur
ERROR_MESSAGES = {
    "not_political": "'{name}' ne semble pas être une personnalité politique française.",
    "no_news": "{name} n'a pas d'actualité aujourd'hui.",
    "mediastack_missing": "Configuration Mediastack manquante.",
    "mediastack_invalid": "Clé API Mediastack invalide.",
    "mediastack_limit": "Limite d'appels Mediastack atteinte. Réessayez plus tard.",
    "llm_error": "Erreur lors de la génération du résumé.",
    "timeout": "Le service a mis trop de temps à répondre.",
}