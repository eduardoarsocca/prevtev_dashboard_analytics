"""
Todas as configurações do projeto via variáveis de ambiente, utilizando Pydantic.
Pydantic é uma biblioteca de validação de dados que facilita a definição e validação de configurações, garantindo que as variáveis de ambiente sejam corretamente configuradas e acessíveis em toda a aplicação.
"""

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    #Firebase
    FIREBASE_DATABASE_URL: str = Field(..., description="URL do Realtime Database do Firebase")
    FIREBASE_CREDENTIALS_JSON: str  | None = Field(None, description="Credenciais do Firebase em formato JSON (string). Usado para produção e ambientes onde o arquivo não pode ser armazenado.")
    FIREBASE_CREDENTIALS_PATH: str  | None = Field(None, description="Caminho para o arquivo de credenciais do Firebase. Usado para desenvolvimento local.")


    #Pipeline
    PIPELINE_INTERVAL_MINUTES: int = Field(30, description="Intervalo de atualização do pipeline de coleta de dados.")
    BRONZE_COLLECTION: str = Field("Bronze", description="Nome da coleção Bronze no banco de dados.")

    # API
    API_HOST: str = Field("0.0.0.0", description="Host para rodar a API.")
    API_PORT: int = Field(8000, description="Porta para rodar a API.")
    API_RELOAD: bool = Field(False, description="Habilitar reload automático para desenvolvimento.")

    # Paths de dados
    DATA_PATH: str = Field("backend/data", description="Caminho para armazenar os dados coletados.")

    # Configurações adicionais podem ser adicionadas aqui conforme necessário.
    class Config:
        env_file = ".env" # Arquivo de variáveis de ambiente
        env_file_encoding = "utf-8" # Codificação do arquivo de variáveis de ambiente


# Instância global das configurações para ser importada e utilizada em toda a aplicação
settings = Settings()