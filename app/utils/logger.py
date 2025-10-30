"""
Configuration du logging pour l'application.
"""

import logging
import sys
from datetime import datetime


def setup_logger(name: str = "clairon") -> logging.Logger:
    """
    Configure et retourne un logger.
    
    Args:
        name: Nom du logger
        
    Returns:
        Logger configuré
    """
    logger = logging.getLogger(name)
    
    # Éviter les duplications de handlers
    if logger.handlers:
        return logger
    
    logger.setLevel(logging.INFO)
    
    # Format avec émojis pour une meilleure lisibilité
    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)s | %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # Handler pour la console
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger


# Logger global
logger = setup_logger()