"""Centralized configuration for InvariantX backend."""

from functools import lru_cache
from typing import List, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="InvariantX")
    app_version: str = Field(default="1.0.0")
    environment: str = Field(default="development")
    log_level: str = Field(default="INFO")

    # CORS
    cors_origins: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173"
    )

    # Database
    database_url: str = Field(default="sqlite:///./invariantx.db")

    # Input validation limits
    max_file_size_bytes: int = Field(default=204_800, ge=1024)
    max_source_chars: int = Field(default=100_000, ge=100)
    max_business_requirements_chars: int = Field(default=15_000, ge=100)

    # LLM Provider Selection ("ollama" default, or "openai_compatible" for Gemini/OpenAI/etc.)
    llm_provider: str = Field(default="ollama")

    # API-Key-Based LLM settings (OpenAI, Groq, OpenRouter, Gemini, etc.)
    llm_api_key: Optional[str] = Field(default=None)
    llm_api_base_url: str = Field(default="https://api.openai.com/v1")
    llm_api_model: str = Field(default="gpt-4o-mini")

    # Ollama Local LLM settings (used when LLM_PROVIDER=ollama)
    ollama_base_url: str = Field(default="http://localhost:11434")
    ollama_model: str = Field(default="qwen2.5-coder:7b")
    llm_temperature: float = Field(default=0.1, ge=0.0, le=1.0)
    llm_timeout: int = Field(default=120, ge=5, le=600)
    llm_num_ctx: int = Field(default=4096, ge=512, le=32768)
    llm_max_retries: int = Field(default=2, ge=0, le=5)

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
