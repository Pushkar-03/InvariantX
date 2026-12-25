"""Abstract LLM provider interface for InvariantX."""

from abc import ABC, abstractmethod
from typing import Optional, Type, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class LLMStatus(BaseModel):
    """Connection and model availability status for the configured LLM."""

    provider: str
    base_url: str
    model: str
    available: bool
    model_installed: bool
    message: str


class LLMProvider(ABC):
    """Clean provider interface enabling future model backends."""

    @abstractmethod
    async def check_availability(self) -> LLMStatus:
        """Check whether the LLM server and configured model are reachable."""

    @abstractmethod
    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[T],
        temperature: Optional[float] = None,
    ) -> T:
        """Submit prompts and return a validated Pydantic model instance."""
