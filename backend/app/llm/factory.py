"""Factory for selecting the configured LLM provider."""

from typing import Optional

from app.core.config import Settings, get_settings
from app.llm.api_provider import OpenAICompatibleProvider
from app.llm.ollama_provider import OllamaProvider
from app.llm.provider import LLMProvider


def get_llm_provider(settings: Optional[Settings] = None) -> LLMProvider:
    """Return the configured LLMProvider instance based on LLM_PROVIDER."""
    cfg = settings or get_settings()
    if cfg.llm_provider.strip().lower() == "ollama":
        return OllamaProvider(settings=cfg)
    return OpenAICompatibleProvider(settings=cfg)
