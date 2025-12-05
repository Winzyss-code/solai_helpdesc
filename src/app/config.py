import os
from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "AI Help Desk"
    environment: str = Field("development", env="ENV")
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000

    database_url: str = Field("sqlite:///./aihelpdesk.db", env="DATABASE_URL")
    redis_url: str = Field("redis://redis:6379/0", env="REDIS_URL")

    jwt_secret_key: str = Field("changeme-secret", env="JWT_SECRET_KEY")
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 60 * 24

    faiss_index_path: str = Field("data/faiss/index.faiss", env="FAISS_INDEX_PATH")
    kb_path: str = Field("docs/kb", env="KB_PATH")

    model_classifier_path: str = Field("models/qwen2.5-1.5b-instruct-q4_0.gguf", env="MODEL_CLASSIFIER_PATH")
    model_generator_path: str = Field("models/llama-3.1-3b-instruct-q4_0.gguf", env="MODEL_GENERATOR_PATH")
    embedding_model_name: str = Field("BAAI/bge-small-en-v1.5", env="EMBEDDING_MODEL_NAME")

    class Config:
        env_file = ".env"
        case_sensitive = False
        protected_namespaces = ('settings_',)


@lru_cache
def get_settings() -> Settings:
    return Settings()


