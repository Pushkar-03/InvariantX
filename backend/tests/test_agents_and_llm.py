"""Unit tests for OllamaProvider and specialized agents (using mocked LLM responses)."""

from unittest.mock import AsyncMock, patch

import httpx
import pytest

from app.agents.business_rules_agent import BusinessRulesAgent
from app.agents.code_quality_agent import CodeQualityAgent
from app.agents.recommendation_agent import RecommendationAgent
from app.core.exceptions import LLMProviderError
from app.llm.ollama_provider import OllamaProvider
from app.llm.provider import LLMProvider, LLMStatus
from app.parsers.python_parser import PythonASTParser
from app.schemas.finding import (
    AgentFindingsResponse,
    FindingPriority,
    RecommendationAgentResponse,
    VerificationStatus,
)


class MockLLMProvider(LLMProvider):
    """Deterministic mock LLM provider for unit testing agents."""

    def __init__(self, payload_by_schema):
        self.payload_by_schema = payload_by_schema

    async def check_availability(self) -> LLMStatus:
        return LLMStatus(
            provider="mock",
            base_url="http://localhost:11434",
            model="mock-model",
            available=True,
            model_installed=True,
            message="Mock available",
        )

    async def generate_structured(self, system_prompt, user_prompt, response_model, temperature=None):
        data = self.payload_by_schema[response_model]
        return response_model.model_validate(data)


@pytest.mark.asyncio
async def test_ollama_unavailable_returns_status():
    provider = OllamaProvider()
    with patch("app.llm.ollama_provider.httpx.AsyncClient.get", side_effect=httpx.ConnectError("Connection refused")):
        status = await provider.check_availability()
    assert status.available is False
    assert status.model_installed is False
    assert "unreachable" in status.message.lower()


@pytest.mark.asyncio
async def test_ollama_invalid_json_raises_provider_error():
    provider = OllamaProvider()
    mock_response = httpx.Response(
        status_code=200,
        json={"message": {"content": "NOT VALID JSON AT ALL"}},
        request=httpx.Request("POST", "http://localhost:11434/api/chat"),
    )
    with patch("app.llm.ollama_provider.httpx.AsyncClient.post", new=AsyncMock(return_value=mock_response)):
        with pytest.raises(LLMProviderError, match="failed after bounded retries"):
            await provider.generate_structured("sys", "user", AgentFindingsResponse)


@pytest.mark.asyncio
async def test_code_quality_business_rules_and_recommendation_agents():
    parser = PythonASTParser()
    ctx = parser.parse(
        "def pay(amount):\n    try:\n        return amount * 0.97\n    except:\n        return 0\n",
        filename="pay.py",
    )

    mock_llm = MockLLMProvider(
        {
            AgentFindingsResponse: {
                "summary": "Found exception handling and precision issues.",
                "findings": [
                    {
                        "title": "Bare except clause",
                        "category": "Exception Handling",
                        "priority": "High",
                        "description": "Bare except catches SystemExit and KeyboardInterrupt.",
                        "start_line": 4,
                        "end_line": 5,
                        "supporting_evidence": "except:",
                        "relevant_business_requirement": None,
                        "needs_clarification": False,
                    }
                ],
            },
            RecommendationAgentResponse: {
                "summary": "Generated 1 recommendation.",
                "recommendations": [
                    {
                        "finding_id": "CQ-001",
                        "engineering_issue": "Swallowing all exceptions hides failures.",
                        "defensive_improvement": "Catch specific exception types and log errors.",
                        "refactoring_suggestion": "Use except ValueError as exc:",
                        "corrective_example": "except ValueError as exc:\n    raise",
                        "unit_test_scenarios": ["Test invalid amount raises ValueError"],
                        "expected_benefit": "Prevents silent failure.",
                    }
                ],
            },
        }
    )

    cq_agent = CodeQualityAgent(mock_llm)
    cq_summary, cq_findings = await cq_agent.run(ctx)
    assert "precision" in cq_summary.lower()
    assert len(cq_findings) == 1
    assert cq_findings[0].finding_id == "CQ-001"
    assert cq_findings[0].priority == FindingPriority.HIGH
    assert cq_findings[0].verification_status == VerificationStatus.OBSERVED

    br_agent = BusinessRulesAgent(mock_llm)
    _, br_findings = await br_agent.run(ctx, "Must use Decimal for money.")
    assert len(br_findings) == 1
    assert br_findings[0].finding_id == "BR-001"

    rec_agent = RecommendationAgent(mock_llm)
    _, enriched = await rec_agent.run(ctx, cq_findings)
    assert enriched[0].recommendation is not None
    assert enriched[0].verification_status == VerificationStatus.RECOMMENDATION_PROPOSED
    assert "Unverified" in enriched[0].recommendation.verification_label


@pytest.mark.integration
@pytest.mark.asyncio
async def test_live_ollama_optional_integration():
    """Optional integration test; requires local Ollama service running."""
    provider = OllamaProvider()
    status = await provider.check_availability()
    if not status.available or not status.model_installed:
        pytest.skip(f"Live Ollama not available: {status.message}")
    assert status.available is True


@pytest.mark.asyncio
async def test_api_provider_missing_key_and_factory():
    from app.core.config import Settings
    from app.llm.api_provider import OpenAICompatibleProvider
    from app.llm.factory import get_llm_provider

    cfg = Settings(llm_provider="openai_compatible", llm_api_key="")
    provider = get_llm_provider(cfg)
    assert isinstance(provider, OpenAICompatibleProvider)

    status = await provider.check_availability()
    assert status.available is False
    assert "LLM_API_KEY" in status.message

    with pytest.raises(LLMProviderError, match="not configured"):
        await provider.generate_structured("sys", "user", AgentFindingsResponse)


@pytest.mark.asyncio
async def test_api_provider_valid_response():
    from app.core.config import Settings
    from app.llm.api_provider import OpenAICompatibleProvider

    cfg = Settings(
        llm_provider="openai_compatible",
        llm_api_key="sk-test-key",
        llm_api_base_url="https://api.openai.com/v1",
        llm_api_model="gpt-4o-mini",
    )
    provider = OpenAICompatibleProvider(cfg)
    status = await provider.check_availability()
    assert status.available is True
    assert status.model == "gpt-4o-mini"

    mock_response = httpx.Response(
        status_code=200,
        json={
            "choices": [
                {
                    "message": {
                        "content": '{"summary": "Clean code.", "findings": []}'
                    }
                }
            ]
        },
        request=httpx.Request("POST", "https://api.openai.com/v1/chat/completions"),
    )
    with patch("app.llm.api_provider.httpx.AsyncClient.post", new=AsyncMock(return_value=mock_response)):
        result = await provider.generate_structured("sys", "user", AgentFindingsResponse)
    assert result.summary == "Clean code."
    assert result.findings == []


def test_default_provider_is_ollama_and_api_url_is_stripped():
    from app.core.config import Settings
    from app.llm.api_provider import OpenAICompatibleProvider
    from app.llm.factory import get_llm_provider

    default_cfg = Settings(_env_file=None)
    assert default_cfg.llm_provider == "ollama"
    assert isinstance(get_llm_provider(default_cfg), OllamaProvider)

    gemini_cfg = Settings(
        _env_file=None,
        llm_provider="openai_compatible",
        llm_api_key="  test-key  ",
        llm_api_base_url="  https://generativelanguage.googleapis.com/v1beta/openai/  ",
        llm_api_model="  gemini-2.0-flash  ",
    )
    provider = OpenAICompatibleProvider(gemini_cfg)
    assert provider.api_key == "test-key"
    assert provider.base_url == "https://generativelanguage.googleapis.com/v1beta/openai"
    assert provider.model == "gemini-2.0-flash"


