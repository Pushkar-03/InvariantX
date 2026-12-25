"""End-to-end API, LangGraph workflow, persistence, and failure-handling tests."""

import time
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.core.exceptions import LLMProviderError
from app.database.connection import Base, engine
from app.llm.provider import LLMProvider, LLMStatus
from app.main import app
from app.schemas.finding import AgentFindingsResponse, RecommendationAgentResponse
from app.schemas.review import ReviewStatus, StageState
from app.services.review_service import ReviewService


class _FakeAvailableLLM(LLMProvider):
    async def check_availability(self) -> LLMStatus:
        return LLMStatus(
            provider="mock",
            base_url="http://localhost:11434",
            model="qwen2.5-coder:7b",
            available=True,
            model_installed=True,
            message="Connected",
        )

    async def generate_structured(self, system_prompt, user_prompt, response_model, temperature=None):
        if response_model is AgentFindingsResponse:
            return AgentFindingsResponse.model_validate(
                {
                    "summary": "Detected potential monetary precision issue.",
                    "findings": [
                        {
                            "title": "Float used for currency",
                            "category": "Monetary Precision",
                            "priority": "High",
                            "description": "Using binary float for currency can introduce rounding errors.",
                            "start_line": 2,
                            "end_line": 3,
                            "supporting_evidence": "return amount * 0.029",
                            "relevant_business_requirement": "Currency calculations must avoid float drift.",
                            "needs_clarification": False,
                        }
                    ],
                }
            )
        return RecommendationAgentResponse.model_validate(
            {
                "summary": "Proposed Decimal remediation.",
                "recommendations": [
                    {
                        "finding_id": "FND-001",
                        "engineering_issue": "Binary floats cannot represent base-10 decimals exactly.",
                        "defensive_improvement": "Use decimal.Decimal with ROUND_HALF_EVEN.",
                        "refactoring_suggestion": "Accept Decimal or integer minor units (cents).",
                        "corrective_example": "from decimal import Decimal\nfee = (amount * Decimal('0.029')).quantize(Decimal('0.01'))",
                        "unit_test_scenarios": ["Verify 0.1 + 0.2 == 0.30 exactly"],
                        "expected_benefit": "Eliminates penny rounding drift.",
                    }
                ],
            }
        )


class _FakeUnavailableLLM(LLMProvider):
    async def check_availability(self) -> LLMStatus:
        return LLMStatus(
            provider="ollama",
            base_url="http://localhost:11434",
            model="qwen2.5-coder:7b",
            available=False,
            model_installed=False,
            message="Ollama service unreachable.",
        )

    async def generate_structured(self, system_prompt, user_prompt, response_model, temperature=None):
        raise LLMProviderError("Unavailable")


class _FakeFailingMidWorkflowLLM(LLMProvider):
    async def check_availability(self) -> LLMStatus:
        return LLMStatus(
            provider="ollama",
            base_url="http://localhost:11434",
            model="qwen2.5-coder:7b",
            available=True,
            model_installed=True,
            message="Connected",
        )

    async def generate_structured(self, system_prompt, user_prompt, response_model, temperature=None):
        raise LLMProviderError("Simulated inference timeout")


@pytest.fixture(autouse=True)
def _reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def _wait_for_completion(client: TestClient, review_id: str, timeout_sec: float = 5.0) -> dict:
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        res = client.get(f"/api/v1/reviews/{review_id}/status")
        assert res.status_code == 200
        data = res.json()
        if data["review_status"] in ("completed", "partially_completed", "failed"):
            return data
        time.sleep(0.05)
    raise AssertionError("Review did not complete within timeout")


def test_health_and_examples_endpoints():
    with TestClient(app) as client:
        health = client.get("/api/v1/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"
        assert health.json()["database"] == "connected"

        examples = client.get("/api/v1/examples")
        assert examples.status_code == 200
        assert len(examples.json()) == 3


def test_full_review_lifecycle_persistence_and_report_download():
    service = ReviewService(llm_provider=_FakeAvailableLLM())
    with patch("app.api.routes.reviews.get_review_service", return_value=service):
        with TestClient(app) as client:
            create_res = client.post(
                "/api/v1/reviews",
                json={
                    "filename": "fee.py",
                    "source_code": "def calc(amount: float) -> float:\n    return amount * 0.029\n",
                    "business_requirements": "Currency calculations must avoid float drift.",
                },
            )
            assert create_res.status_code == 202
            review_id = create_res.json()["review_id"]

            progress = _wait_for_completion(client, review_id)
            assert progress["review_status"] == ReviewStatus.COMPLETED.value

            # Retrieve detail
            detail_res = client.get(f"/api/v1/reviews/{review_id}")
            assert detail_res.status_code == 200
            detail = detail_res.json()
            assert detail["filename"] == "fee.py"
            assert detail["code_statistics"]["function_count"] == 1
            assert len(detail["findings"]) == 1
            assert detail["findings"][0]["finding_id"] == "FND-001"
            assert detail["findings"][0]["recommendation"] is not None

            # List history & dashboard
            hist_res = client.get("/api/v1/reviews")
            assert hist_res.status_code == 200
            assert len(hist_res.json()) == 1

            dash_res = client.get("/api/v1/dashboard")
            assert dash_res.status_code == 200
            assert dash_res.json()["total_reviews"] == 1
            assert dash_res.json()["total_observations"] == 1

            # JSON report download
            report_res = client.get(f"/api/v1/reviews/{review_id}/report")
            assert report_res.status_code == 200
            assert "attachment" in report_res.headers.get("content-disposition", "")
            report_json = report_res.json()
            assert report_json["review_id"] == review_id
            assert len(report_json["findings"]) == 1

            # Delete review
            del_res = client.delete(f"/api/v1/reviews/{review_id}")
            assert del_res.status_code == 204
            assert client.get(f"/api/v1/reviews/{review_id}").status_code == 404


def test_unavailable_ollama_partial_mode():
    service = ReviewService(llm_provider=_FakeUnavailableLLM())
    with patch("app.api.routes.reviews.get_review_service", return_value=service):
        with TestClient(app) as client:
            res = client.post(
                "/api/v1/reviews",
                json={"filename": "sample.py", "source_code": "def f(x: int) -> int:\n    return x + 1\n"},
            )
            assert res.status_code == 202
            review_id = res.json()["review_id"]

            progress = _wait_for_completion(client, review_id)
            assert progress["review_status"] == ReviewStatus.PARTIALLY_COMPLETED.value

            detail = client.get(f"/api/v1/reviews/{review_id}").json()
            assert detail["code_statistics"]["function_count"] == 1
            assert detail["findings"] == []
            assert detail["review_summary"]["ai_analysis_available"] is False


def test_workflow_failure_handling_on_llm_error():
    service = ReviewService(llm_provider=_FakeFailingMidWorkflowLLM())
    with patch("app.api.routes.reviews.get_review_service", return_value=service):
        with TestClient(app) as client:
            res = client.post(
                "/api/v1/reviews",
                json={"filename": "sample.py", "source_code": "x = 1\n"},
            )
            review_id = res.json()["review_id"]
            progress = _wait_for_completion(client, review_id)
            assert progress["review_status"] == ReviewStatus.PARTIALLY_COMPLETED.value
            failed_stages = [s for s in progress["stages"] if s["status"] == StageState.FAILED.value]
            assert len(failed_stages) >= 1


def test_invalid_submission_returns_422():
    with TestClient(app) as client:
        res = client.post(
            "/api/v1/reviews",
            json={"filename": "bad.txt", "source_code": "x = 1"},
        )
        assert res.status_code == 422
