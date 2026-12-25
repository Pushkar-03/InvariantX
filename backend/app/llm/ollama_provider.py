"""Ollama local LLM provider implementation."""

import json
import re
from typing import Optional, Type, TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from app.core.config import Settings, get_settings
from app.core.exceptions import LLMProviderError
from app.core.logging import get_logger
from app.llm.provider import LLMProvider, LLMStatus

T = TypeVar("T", bound=BaseModel)
logger = get_logger(__name__)


def _extract_json_object(raw_text: str) -> str:
    """Extract a JSON object from raw model text, stripping markdown fences if present."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        return fence_match.group(1).strip()

    first_brace = cleaned.find("{")
    last_brace = cleaned.rfind("}")
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        return cleaned[first_brace : last_brace + 1]
    return cleaned


class OllamaProvider(LLMProvider):
    """Local Ollama REST API client with availability checks, retries, and schema validation."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self.settings = settings or get_settings()
        self.base_url = self.settings.ollama_base_url.rstrip("/")
        self.model = self.settings.ollama_model
        self.timeout = self.settings.llm_timeout
        self.temperature = self.settings.llm_temperature
        self.num_ctx = self.settings.llm_num_ctx
        self.max_retries = self.settings.llm_max_retries

    async def check_availability(self) -> LLMStatus:
        """Query Ollama /api/tags to verify connectivity and model presence."""
        url = f"{self.base_url}/api/tags"
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(url)
                response.raise_for_status()
                payload = response.json()
        except httpx.HTTPError as exc:
            return LLMStatus(
                provider="ollama",
                base_url=self.base_url,
                model=self.model,
                available=False,
                model_installed=False,
                message=f"Ollama service unreachable at {self.base_url}: {type(exc).__name__}",
            )
        except Exception as exc:
            return LLMStatus(
                provider="ollama",
                base_url=self.base_url,
                model=self.model,
                available=False,
                model_installed=False,
                message=f"Failed to check Ollama status: {type(exc).__name__}",
            )

        models = [m.get("name", "") for m in payload.get("models", []) if isinstance(m, dict)]
        base_model_name = self.model.split(":")[0]
        model_installed = any(
            m == self.model or m.startswith(f"{self.model}:") or m.split(":")[0] == base_model_name
            for m in models
        )

        if not model_installed:
            return LLMStatus(
                provider="ollama",
                base_url=self.base_url,
                model=self.model,
                available=True,
                model_installed=False,
                message=(
                    f"Ollama is running, but model '{self.model}' was not found. "
                    f"Run: ollama pull {self.model}"
                ),
            )

        return LLMStatus(
            provider="ollama",
            base_url=self.base_url,
            model=self.model,
            available=True,
            model_installed=True,
            message=f"Connected to Ollama with model '{self.model}'.",
        )

    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[T],
        temperature: Optional[float] = None,
    ) -> T:
        """Call Ollama /api/chat with JSON format and validate against response_model."""
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": self.temperature if temperature is None else temperature,
                "num_ctx": self.num_ctx,
            },
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        last_error: Optional[str] = None
        attempts = self.max_retries + 1

        for attempt in range(1, attempts + 1):
            try:
                async with httpx.AsyncClient(timeout=float(self.timeout)) as client:
                    response = await client.post(url, json=payload)
                    response.raise_for_status()
                    data = response.json()

                raw_content = data.get("message", {}).get("content", "")
                if not raw_content:
                    raise LLMProviderError("Ollama returned an empty response body.")

                json_str = _extract_json_object(raw_content)
                parsed_json = json.loads(json_str)
                return response_model.model_validate(parsed_json)

            except httpx.TimeoutException as exc:
                last_error = f"Ollama request timed out after {self.timeout}s."
                logger.warning(
                    "LLM timeout",
                    extra={"extra_data": {"attempt": attempt, "model": self.model}},
                )
            except httpx.HTTPError as exc:
                last_error = f"Ollama HTTP error: {exc}"
                logger.warning(
                    "LLM HTTP failure",
                    extra={"extra_data": {"attempt": attempt, "error": type(exc).__name__}},
                )
            except (json.JSONDecodeError, ValidationError) as exc:
                last_error = f"Invalid structured JSON from model: {exc}"
                logger.warning(
                    "LLM structured output validation failed",
                    extra={"extra_data": {"attempt": attempt, "error": type(exc).__name__}},
                )
            except LLMProviderError as exc:
                last_error = exc.message

        raise LLMProviderError(
            "Local LLM inference failed after bounded retries.",
            detail=last_error,
        )
