"""
Conexão singleton com o Firebase para evitar múltiplas conexões e otimizar o desempenho.
Inicializa uma única instância do Firebase e a reutiliza em toda a aplicação, garantindo eficiência e consistência.
"""

import json
import firebase_admin
from firebase_admin import credentials, db
from backend.core.config import settings
from backend.core.logger import get_logger

logger = get_logger(__name__)

_app = None


def get_firebase_app():
    """
    Retorna a instância singleton do Firebase App. Se a instância ainda não foi criada, ela é inicializada.
    """
    global _app # Variável global para armazenar a instância do Firebase App

    if _app is not None:
        return _app
    
    try:
        # Credenciais via variável de ambiente (string JSON)
        if settings.FIREBASE_CREDENTIALS_JSON:
            cred_dict = json.loads(settings.FIREBASE_CREDENTIALS_JSON)
            cred = credentials.Certificate(cred_dict)
            logger.info("Firebase credentials loaded from environment variable.")
        # Credenciais via caminho para o arquivo (apenas para desenvolvimento local)
        elif settings.FIREBASE_CREDENTIALS_PATH:
            cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
            logger.info("Firebase credentials loaded from file path.")
        else:
            raise ValueError("Firebase credentials not provided.")
        
        _app = firebase_admin.initialize_app(cred, {
            "databaseURL": settings.FIREBASE_DATABASE_URL
        })
        logger.info("Firebase app initialized successfully.")
        return _app
    
    except Exception as e:
        logger.error(f"Error initializing Firebase app: {e}")
        raise

def get_database():
    """
    Retorna a referência ao Realtime Database do Firebase usando a instância singleton do Firebase App.
    """
    get_firebase_app() # Garantir que o Firebase App esteja inicializado
    return db