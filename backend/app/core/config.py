from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/financial_docs"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_DB: str = "financial_docs"

    # LLM APIs
    OPENAI_API_KEY: str
    ANTHROPIC_API_KEY: Optional[str] = None

    # Vector Store
    CHROMA_PERSIST_DIRECTORY: str = "./chroma_db"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Application
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    UPLOAD_DIR: str = "./backend/uploads"
    MAX_FILE_SIZE: int = 10485760  # 10MB

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()