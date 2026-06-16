"""
Camada Silver: Transforma os dados brutos da camada Bronze em um formato mais estruturado e limpo
Princípio: Garantir a qualidade e a consistência dos dados para análises e relatórios
Responsabilidades:
- Limpar e transformar os dados brutos da camada Bronze
- Validar a qualidade dos dados e corrigir inconsistências
- Armazenar os dados transformados em um formato otimizado para consultas (ex: Parquet, Delta Lake)
- Monitorar a qualidade dos dados e registrar quaisquer problemas encontrados
"""

import os
import pandas as pd
import numpy as np
from pathlib import Path
from backend.core.config import settings
from backend.core.logger import get_logger
from backend.pipeline.bronze import extrair

logger = get_logger(__name__)

def transformar(dados_bronze: dict) -> pd.DataFrame:
    """
    Recebe payload Bronze e retorna um DataFrame limpo e estruturado.
    1. Normaliza os dados para um DataFrame.
    2. Limpa e transforma os dados.
    3. Aplica tipagem correta.
    4. Enriquecer os dados com novas colunas ou informações.
    5. Salva o DataFrame transformado na camada Silver.
    6. Retorna o DataFrame transformado.
    """
    logger.info("[SILVER] Iniciando transformação dos dados da camada Bronze.")

    dados = dados_bronze.get("dados", {})

    #Normaliza os dados para um DataFrame
    if isinstance(dados, dict):
        df = pd.DataFrame(dados.values())
    elif isinstance(dados, list):
        df = pd.DataFrame(dados)
    else:
        raise ValueError(f"[SILVER]: Formato inesperado de dados: {type(dados)}")
    
    df = _limpar(df) # Limpa e transforma os dados
    logger.info(f"[SILVER] Transformação concluída: {len(df)} registros processados.")
    df = _tipar(df) # Aplica tipagem correta
    logger.info(f"[SILVER] Tipagem aplicada com sucesso.")
    df = _enriquecer(df) # Enriquecer os dados com novas colunas ou informações
    logger.info(f"[SILVER] Enriquecimento concluído.")


    _salvar_silver(df)


    logger.info(f"[SILVER]: Transformação e armazenamento na camada Silver concluídos com sucesso. {len(df)} linhas e {len(df.columns)} colunas.")
    return df


def _limpar(df: pd.DataFrame) -> pd.DataFrame:
    """
    Limpa e transforma os dados:
        - Remove duplicatas
        - Remove linhas sem ID
        - Limpa strings e remove espaços extras
        - Converte strings vazias para NaN
    """
    df = df.drop_duplicates() # Remove duplicatas

    # Remover linhas sem ID
    if 'id' in df.columns:
        df = df.dropna(subset=["id"])

    # Limpar strings e remover espaços extras
    str_cols = df.select_dtypes(include="object").columns
    # Converter strings vazias para NaN
    for col in str_cols: 
        df[col] = df[col].astype(str).str.strip().str.lower() # Padroniza para minúsculas
        df[col] = df[col].replace({
            "nan": np.nan, 
            "none":np.nan, 
            "": np.nan, 
            "null": np.nan
        }) 
    return df

def _tipar(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aplica tipagem correta:
        - Converte colunas de data para datetime
        - Converte colunas numéricas para float ou int
    """
    if 'data' in df.columns:
        df['data'] = pd.to_datetime(df['data'], errors='coerce') # Converte colunas de data para datetime
    
    if 'valor' in df.columns:
        df['valor'] = pd.to_numeric(df['valor'], errors='coerce') # Converte colunas numéricas para float ou int

    if "quantidade" in df.columns:
        df['quantidade'] = pd.to_numeric(df['quantidade'], errors='coerce') # Converte colunas numéricas para float ou int
    
    return df


def _enriquecer(df: pd.DataFrame) -> pd.DataFrame:
    """
    Enriquecer os dados com novas colunas ou informações:
    - Extrai ano, mês, dia da semana, trimestre de colunas de data
    """
    if "data" in df.columns:
        df['ano'] = df['data'].dt.year
        df['mes'] = df['data'].dt.month
        df['mes_ano'] = df['data'].dt.to_period("M").astype(str)
        df['dia_semana'] = df['data'].dt.day_name()
        df['trimestre'] = df['data'].dt.quarter
    return df

def _salvar_silver(df:pd.DataFrame) -> None:
    """
    Salva o DataFrame transformado na camada Silver:
    - Define o caminho para a camada Silver
    - Cria o diretório se não existir
    - Salva o DataFrame em formato Parquet
    """
    path = os.path.join(settings.DATA_PATH, "silver") # Define o caminho para a camada Silver
    os.makedirs(path, exist_ok=True) # Cria o diretório se não existir

    filepath = os.path.join(path, 'clean.parquet') # Define o nome do arquivo Parquet
    df.to_parquet(filepath, index=False) # Salva o DataFrame em formato Parquet
    logger.debug(f"[SILVER]: Salvo em {filepath} com sucesso.") # Log de debug para confirmar que o arquivo foi salvo corretamente


def ler_silver() -> pd.DataFrame:
    """
    Lê o DataFrame da camada Silver:
    - Define o caminho para o arquivo Parquet
    - Verifica se o arquivo existe
    - Retorna o DataFrame lido ou um DataFrame vazio se o arquivo não existir
    """
    filepath = Path(settings.DATA_PATH) / "silver" / "clean.parquet" # Define o caminho para o arquivo Parquet
    
    if not filepath.exists():
        logger.warning(f"[SILVER]: Arquivo {filepath} não encontrado. Retornando DataFrame vazio.")
        return pd.DataFrame() # Retorna um DataFrame vazio se o arquivo não existir
    
    try:
        df = pd.read_parquet(filepath) # Lê o DataFrame do arquivo Parquet
        logger.info(f"[SILVER]: Arquivo {filepath} lido com sucesso. {len(df)} registros carregados.")
        return df
    except Exception as e:
        logger.error(f"[SILVER]: Erro inesperado ao ler o arquivo {filepath}: {e}")
        return pd.DataFrame() # Retorna um DataFrame vazio em caso de erro ao ler