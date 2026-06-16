"""
Camada Bronze: Extrai dados brutos do Firebase e preserva sem transformação
Princípio: Manter os dados originais para garantir a integridade e permitir análises futuras
Responsabilidades:
- Extrair dados do Firebase
- Armazenar os dados brutos em um formato estruturado (ex: JSON, Parquet)
- Garantir a segurança e a conformidade dos dados
- Monitorar a qualidade dos dados e registrar quaisquer problemas encontrados
"""

import json
import os
from pathlib import Path
from datetime import datetime
from backend.core.firebase import get_database
from backend.core.config import settings
from backend.core.logger import get_logger

logger = get_logger(__name__)

def extrair(colecao: str | None = None) -> dict:
    """
    1. Extrai dados brutos do Firebase.
    2. Salva Json bruto na camada bronze.
    3. Retorna os dados com dict.
    """

    colecao = colecao or settings.BRONZE_COLLECTION
    logger.info(f"[BRONZE] Iniciando extração da coleção: {colecao}")

    try:
        database = get_database() # Conecta ao Firebase
        ref = database.reference(f"/{colecao}") # Referência para a coleção específica
        dados = ref.get() # Extrai os dados brutos

        if dados is None:
            logger.warning(f"[BRONZE] Coleção '{colecao}' retornou vazia.")
            return {}
        
        # Adiciona metadados de extração
        payload = {
            "_meta": {
                "extraido_em": datetime.now(datetime.timezone.utc).isoformat(),
                "colecao": colecao,
                "total_registros": len(dados) if isinstance(dados, (dict, list)) else 0
            },
            "dados": dados
        }

        # Persiste na camada bronze
        _salvar_bronze(payload, colecao) # Salva o JSON bruto na camada bronze

        logger.info(f"[BRONZE]  Extração concluída: {payload['_meta']['total_registros']} registros extraídos.")
        return payload
    
    except Exception as e:
        logger.error(f"[BRONZE] Erro durante a extração: {e}")
        raise


def _salvar_bronze(payload: dict, colecao: str) -> None:
    """Salva o JSON bruto na camada bronze.
    Args:
        payload (dict): Dados brutos a serem salvos.
        colecao (str): Nome da coleção para organizar os arquivos.
    """

    path = Path(settings.DATA_PATH) / "bronze" # Define o caminho para a camada bronze
    os.makedirs(path, exist_ok=True) # Garante que o diretório exista

    filepath = path / f"{colecao}.json" # Define o caminho completo do arquivo
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload,  f, ensure_ascii=False, indent=2, default=str) # Salva o JSON bruto na camada bronze
    logger.info(f"[BRONZE] Dados salvos na camada bronze: {filepath}")


def ler_bronze(colecao: str) -> dict:
    """
    Lê a última extração da camada bronze para a coleção especificada (sem ir ao Firebase).
    Args:
        colecao (str): Nome da coleção a ser lida.
    Returns:
        dict: Dados brutos lidos da camada bronze.
    """

    colecao = colecao or settings.BRONZE_COLLECTION
    filepath = Path(settings.DATA_PATH) / "bronze" / f"{colecao}.json" # Define o caminho completo do arquivo
    
    if not filepath.exists():
        logger.warning(f"[BRONZE] Arquivo {filepath} não encontrado. Retornando dict vazio.")
        return {} # Retorna um dict vazio se o arquivo não existir
    
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f) # Lê o JSON bruto da camada bronze e retorna como dict
    except Exception as e:
        logger.error(f"[BRONZE] Erro inesperado ao ler o arquivo {filepath}: {e}")
        return {} # Retorna um dict vazio em caso de erro ao ler
