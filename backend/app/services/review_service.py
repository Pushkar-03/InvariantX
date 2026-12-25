"""Review orchestration and lifecycle management service.

Background Task Durability Note:
Version 1.0 uses FastAPI/asyncio background tasks in-process for a local,
single-user MVP. If the backend process restarts mid-review, in-flight
background tasks will not resume automatically.
"""

import asyncio
from datetime import datetime, timezone
from typing import Dict, List, Optional
from uuid import uuid4

from app.core.exceptions import ResourceNotFoundError
from app.core.logging import get_logger
from app.database.connection import SessionLocal
from app.database.repository import ReviewRepository
from app.llm.ollama_provider import OllamaProvider
from app.llm.provider import LLMProvider
from app.schemas.review import (
    AgentExecutionStatus,
    DashboardStatsResponse,
    ReviewDetailResponse,
    ReviewListItem,
    ReviewProgressResponse,
    ReviewStatus,
    StageState,
)
from app.services.report_service import build_review_summary
from app.services.validation_service import validate_submission
from app.workflows.review_graph import (
    LIFECYCLE_STAGES,
    ReviewOrchestrator,
    build_initial_stage_statuses,
)

logger = get_logger(__name__)

# In-memory progress store for active/recent reviews (polled by GET /status)
_PROGRESS_STORE: Dict[str, ReviewProgressResponse] = {}


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ReviewService:
    """Coordinates validation, background LangGraph execution, and SQLite persistence."""

    def __init__(self, llm_provider: Optional[LLMProvider] = None) -> None:
        self.llm_provider = llm_provider or OllamaProvider()

    def start_review(
        self,
        filename: str,
        source_code: str,
        business_requirements: Optional[str] = None,
    ) -> ReviewProgressResponse:
        """Validate input, create DB stub, and launch background LangGraph execution."""
        clean_filename, clean_code, clean_req = validate_submission(
            filename=filename,
            source_code=source_code,
            business_requirements=business_requirements,
        )

        review_id = uuid4().hex[:12]
        now = _utcnow()

        statuses = build_initial_stage_statuses()
        statuses["Validating Input"] = AgentExecutionStatus(
            agent_name="Validating Input",
            status=StageState.COMPLETED,
            started_at=now,
            completed_at=now,
            execution_duration=0.0,
            summary=f"Validated {clean_filename} ({len(clean_code)} chars).",
        )

        with SessionLocal() as db:
            repo = ReviewRepository(db)
            repo.create_review_stub(
                review_id=review_id,
                filename=clean_filename,
                business_requirements=clean_req,
                created_at=now,
            )

        progress = ReviewProgressResponse(
            review_id=review_id,
            review_status=ReviewStatus.RUNNING,
            current_stage="Parsing Source Code",
            stages=[statuses[s] for s in LIFECYCLE_STAGES],
            errors=[],
        )
        _PROGRESS_STORE[review_id] = progress

        asyncio.create_task(
            self._run_workflow_background(
                review_id=review_id,
                filename=clean_filename,
                source_code=clean_code,
                business_requirements=clean_req,
                initial_statuses=statuses,
                started_at=now,
            )
        )
        return progress

    async def _run_workflow_background(
        self,
        review_id: str,
        filename: str,
        source_code: str,
        business_requirements: Optional[str],
        initial_statuses: Dict[str, AgentExecutionStatus],
        started_at: datetime,
    ) -> None:
        """Execute LangGraph orchestrator and persist results to SQLite."""
        def on_progress(
            rid: str,
            stage: str,
            statuses: Dict[str, AgentExecutionStatus],
            errors: List[str],
        ) -> None:
            _PROGRESS_STORE[rid] = ReviewProgressResponse(
                review_id=rid,
                review_status=ReviewStatus.RUNNING,
                current_stage=stage,
                stages=[statuses[s] for s in LIFECYCLE_STAGES],
                errors=list(errors),
            )

        orchestrator = ReviewOrchestrator(llm_provider=self.llm_provider)

        try:
            final_state = await orchestrator.execute(
                review_id=review_id,
                filename=filename,
                source_code=source_code,
                business_requirements=business_requirements,
                initial_statuses=initial_statuses,
                on_progress=on_progress,
            )

            t_save_start = _utcnow()
            statuses = dict(final_state["agent_statuses"])
            statuses["Saving Report"] = AgentExecutionStatus(
                agent_name="Saving Report",
                status=StageState.RUNNING,
                started_at=t_save_start,
            )
            on_progress(review_id, "Saving Report", statuses, final_state["errors"])

            completed_at = final_state.get("completed_at") or _utcnow()
            duration = round((completed_at - started_at).total_seconds(), 3)

            summary = build_review_summary(
                findings=final_state["consolidated_findings"],
                ai_available=final_state["ai_available"],
                errors=final_state["errors"],
                status=final_state["review_status"],
            )

            t_save_end = _utcnow()
            statuses["Saving Report"] = AgentExecutionStatus(
                agent_name="Saving Report",
                status=StageState.COMPLETED,
                started_at=t_save_start,
                completed_at=t_save_end,
                execution_duration=round((t_save_end - t_save_start).total_seconds(), 3),
                summary="Saved structured report to SQLite.",
            )
            statuses["Review Completed"] = AgentExecutionStatus(
                agent_name="Review Completed",
                status=StageState.COMPLETED,
                started_at=t_save_end,
                completed_at=t_save_end,
                execution_duration=0.0,
                summary=f"Finished with status: {final_state['review_status'].value}.",
            )

            stage_list = [statuses[s] for s in LIFECYCLE_STAGES]

            with SessionLocal() as db:
                repo = ReviewRepository(db)
                repo.save_completed_review(
                    review_id=review_id,
                    status=final_state["review_status"],
                    completed_at=completed_at,
                    processing_duration=duration,
                    code_context=final_state["code_context"],
                    review_summary=summary,
                    findings=final_state["consolidated_findings"],
                    agent_executions=stage_list,
                )

            _PROGRESS_STORE[review_id] = ReviewProgressResponse(
                review_id=review_id,
                review_status=final_state["review_status"],
                current_stage="Review Completed",
                stages=stage_list,
                errors=final_state["errors"],
            )
        except Exception as exc:
            logger.exception(
                "Unhandled error during background review workflow",
                extra={"extra_data": {"review_id": review_id}},
            )
            completed_at = _utcnow()
            err_msg = f"Unexpected workflow error: {type(exc).__name__}"
            statuses = dict(initial_statuses)
            statuses["Review Completed"] = AgentExecutionStatus(
                agent_name="Review Completed",
                status=StageState.FAILED,
                started_at=completed_at,
                completed_at=completed_at,
                error_message=err_msg,
            )
            stage_list = [statuses[s] for s in LIFECYCLE_STAGES]
            summary = build_review_summary(
                findings=[],
                ai_available=False,
                errors=[err_msg],
                status=ReviewStatus.FAILED,
            )
            with SessionLocal() as db:
                repo = ReviewRepository(db)
                repo.save_completed_review(
                    review_id=review_id,
                    status=ReviewStatus.FAILED,
                    completed_at=completed_at,
                    processing_duration=round((completed_at - started_at).total_seconds(), 3),
                    code_context=None,
                    review_summary=summary,
                    findings=[],
                    agent_executions=stage_list,
                )
            _PROGRESS_STORE[review_id] = ReviewProgressResponse(
                review_id=review_id,
                review_status=ReviewStatus.FAILED,
                current_stage="Review Completed",
                stages=stage_list,
                errors=[err_msg],
            )

    def get_progress(self, review_id: str) -> ReviewProgressResponse:
        if review_id in _PROGRESS_STORE:
            return _PROGRESS_STORE[review_id]

        with SessionLocal() as db:
            repo = ReviewRepository(db)
            detail = repo.get_review_detail(review_id)
            if not detail:
                raise ResourceNotFoundError(f"Review '{review_id}' not found.")
            return ReviewProgressResponse(
                review_id=detail.id,
                review_status=detail.status,
                current_stage="Review Completed" if detail.completed_at else "Running",
                stages=detail.agent_executions,
                errors=(
                    detail.review_summary.analysis_limitations
                    if detail.review_summary
                    else []
                ),
            )

    def list_reviews(
        self,
        search: Optional[str] = None,
        status_filter: Optional[str] = None,
    ) -> List[ReviewListItem]:
        with SessionLocal() as db:
            return ReviewRepository(db).list_reviews(search=search, status_filter=status_filter)

    def get_review_detail(self, review_id: str) -> ReviewDetailResponse:
        with SessionLocal() as db:
            detail = ReviewRepository(db).get_review_detail(review_id)
            if not detail:
                raise ResourceNotFoundError(f"Review '{review_id}' not found.")
            return detail

    def delete_review(self, review_id: str) -> None:
        with SessionLocal() as db:
            deleted = ReviewRepository(db).delete_review(review_id)
            if not deleted:
                raise ResourceNotFoundError(f"Review '{review_id}' not found.")
        _PROGRESS_STORE.pop(review_id, None)

    def get_dashboard_stats(self) -> DashboardStatsResponse:
        with SessionLocal() as db:
            return ReviewRepository(db).get_dashboard_stats()
