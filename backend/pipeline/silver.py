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


    _salver_silver(df)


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

