"""OpenAI-compatible API-key LLM provider implementation.

Supports OpenAI, Groq, OpenRouter, Together, Mistral, Gemini OpenAI-compat,
and any other provider implementing POST /chat/completions.
"""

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


class OpenAICompatibleProvider(LLMProvider):
    """API-key-based LLM provider using OpenAI-compatible /chat/completions."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self.settings = settings or get_settings()
        self.api_key = (self.settings.llm_api_key or "").strip()
        self.base_url = self.settings.llm_api_base_url.strip().rstrip("/")
        self.model = self.settings.llm_api_model.strip()
        self.timeout = self.settings.llm_timeout
        self.temperature = self.settings.llm_temperature
        self.max_retries = self.settings.llm_max_retries

    async def check_availability(self) -> LLMStatus:
        """Verify that LLM_API_KEY is configured (without logging the key)."""
        if not self.api_key:
            return LLMStatus(
                provider="api",
                base_url=self.base_url,
                model=self.model,
                available=False,
                model_installed=False,
                message="LLM_API_KEY is not set in backend/.env. Add your API key to enable AI agents.",
            )

        return LLMStatus(
            provider="api",
            base_url=self.base_url,
            model=self.model,
            available=True,
            model_installed=True,
            message=f"API key configured for model '{self.model}'.",
        )

    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[T],
        temperature: Optional[float] = None,
    ) -> T:
        """Call /chat/completions with JSON mode and validate against response_model."""
        if not self.api_key:
            raise LLMProviderError(
                "LLM_API_KEY is not configured.",
                detail="Set LLM_API_KEY in backend/.env to run AI review agents.",
            )

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "temperature": self.temperature if temperature is None else temperature,
            "response_format": {"type": "json_object"},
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
                    response = await client.post(url, headers=headers, json=payload)

                    # Some OpenAI-compatible endpoints reject response_format; retry once without it
                    if response.status_code == 400 and "response_format" in payload:
                        fallback_payload = {k: v for k, v in payload.items() if k != "response_format"}
                        response = await client.post(url, headers=headers, json=fallback_payload)

                    response.raise_for_status()
                    data = response.json()

                choices = data.get("choices", [])
                raw_content = (
                    choices[0].get("message", {}).get("content", "")
                    if choices
                    else ""
                )
                if not raw_content:
                    raise LLMProviderError("LLM API returned an empty response body.")

                json_str = _extract_json_object(raw_content)
                parsed_json = json.loads(json_str)
                return response_model.model_validate(parsed_json)

            except httpx.TimeoutException:
                last_error = f"LLM API request timed out after {self.timeout}s."
                logger.warning(
                    "LLM API timeout",
                    extra={"extra_data": {"attempt": attempt, "model": self.model}},
                )
            except httpx.HTTPStatusError as exc:
                status_code = exc.response.status_code
                last_error = f"LLM API returned HTTP {status_code}."
                logger.warning(
                    "LLM API HTTP error",
                    extra={"extra_data": {"attempt": attempt, "status_code": status_code}},
                )
                if status_code in (401, 403):
                    raise LLMProviderError(
                        "LLM API authentication failed.",
                        detail=f"HTTP {status_code}: Check LLM_API_KEY in backend/.env.",
                    ) from exc
            except httpx.HTTPError as exc:
                last_error = f"LLM API network error: {type(exc).__name__}"
                logger.warning(
                    "LLM API network error",
                    extra={"extra_data": {"attempt": attempt, "error": type(exc).__name__}},
                )
            except (json.JSONDecodeError, ValidationError) as exc:
                last_error = f"Invalid structured JSON from model: {exc}"
                logger.warning(
                    "LLM API structured output validation failed",
                    extra={"extra_data": {"attempt": attempt, "error": type(exc).__name__}},
                )
            except LLMProviderError as exc:
                last_error = exc.message

        raise LLMProviderError(
            "LLM API inference failed after bounded retries.",
            detail=last_error,
        )
