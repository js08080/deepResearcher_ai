"""
Configuration management using Pydantic Settings.
Loads from .env file with defaults, supports multiple environments.
"""

from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Configuration
    service_host: str = "0.0.0.0"
    service_port: int = 8000
    environment: str = "development"

    # OpenRouter Configuration
    openrouter_api_key: str
    openrouter_base_url: str = "https://openrouter.ai/api/v1"

    # Hugging Face
    huggingface_token: str
    sentence_transformer_home: str = "./model_cache"

    # External APIs
    newsapi_key: str = ""
    semantic_scholar_api_key: str = ""

    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/app.log"

    # Storage
    data_dir: str = "./data"
    checkpoint_dir: str = "./data/checkpoints"
    session_dir: str = "./data/sessions"
    metrics_dir: str = "./data/metrics"

    # Session Configuration
    session_max_concurrent: int = 10
    session_timeout_hours: int = 24
    session_cleanup_interval_hours: int = 6

    # Research Configuration
    max_research_depth: str = "deep"
    default_research_timeout_seconds: int = 600
    default_max_sources: int = 50

    # Vector Database (Chroma)
    chroma_db_dir: str = "./data/chroma_db"
    embedding_model: str = "sentence-transformers/all-mpnet-base-v2"
    embedding_dimension: int = 768

    # Rate Limiting
    arxiv_request_delay_seconds: float = 3.0
    api_retry_max_attempts: int = 5
    api_retry_min_wait_seconds: int = 2
    api_retry_max_wait_seconds: int = 60

    # LLM Models (via OpenRouter)
    primary_model: str = "openai/gpt-4"
    retrieval_model: str = "openai/gpt-3.5-turbo"
    reasoning_model: str = "anthropic/claude-3-sonnet"
    max_tokens_response: int = 2000
    max_tokens_context: int = 4000

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    def ensure_directories_exist(self) -> None:
        """Create necessary data directories if they don't exist."""
        for dir_path in [
            self.data_dir,
            self.checkpoint_dir,
            self.session_dir,
            self.metrics_dir,
            self.chroma_db_dir,
            "logs",
            self.sentence_transformer_home,
        ]:
            Path(dir_path).mkdir(parents=True, exist_ok=True)


# Global settings instance
_settings = None


def get_settings() -> Settings:
    """Get or create global settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
        _settings.ensure_directories_exist()
    return _settings
