"""Review, LLM status, Dashboard, and Examples API routes."""

import json
from typing import List, Optional

from fastapi import APIRouter, File, Form, Query, Response, UploadFile, status

from app.core.exceptions import InputValidationError
from app.llm.factory import get_llm_provider
from app.llm.provider import LLMStatus
from app.schemas.review import (
    DashboardStatsResponse,
    ReviewCreateRequest,
    ReviewDetailResponse,
    ReviewListItem,
    ReviewProgressResponse,
)
from app.services.example_service import list_examples
from app.services.report_service import build_report_export
from app.services.review_service import ReviewService

router = APIRouter(prefix="/api/v1", tags=["reviews"])

_review_service = ReviewService()


def get_review_service() -> ReviewService:
    return _review_service


@router.get("/llm/status", response_model=LLMStatus)
async def get_llm_status() -> LLMStatus:
    """Return configured LLM provider connection and model availability."""
    provider = get_llm_provider()
    return await provider.check_availability()


@router.post("/reviews", response_model=ReviewProgressResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_review(payload: ReviewCreateRequest) -> ReviewProgressResponse:
    """Create a new code review job from pasted Python source code."""
    return get_review_service().start_review(
        filename=payload.filename,
        source_code=payload.source_code,
        business_requirements=payload.business_requirements,
    )


@router.post("/reviews/upload", response_model=ReviewProgressResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_review_file(
    file: UploadFile = File(...),
    business_requirements: Optional[str] = Form(default=None),
) -> ReviewProgressResponse:
    """Create a new code review job from an uploaded .py file."""
    raw_bytes = await file.read()
    try:
        source_code = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise InputValidationError(
            "Uploaded file is not valid UTF-8 text.",
            detail="Please upload a UTF-8 encoded Python (.py) source file.",
        ) from exc

    return get_review_service().start_review(
        filename=file.filename or "uploaded_code.py",
        source_code=source_code,
        business_requirements=business_requirements,
    )


@router.get("/reviews", response_model=List[ReviewListItem])
def list_reviews(
    search: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
) -> List[ReviewListItem]:
    """Retrieve review history with optional filename search and status filtering."""
    return get_review_service().list_reviews(search=search, status_filter=status_filter)


@router.get("/reviews/{review_id}", response_model=ReviewDetailResponse)
def get_review_detail(review_id: str) -> ReviewDetailResponse:
    """Retrieve full details for a completed or in-progress review."""
    return get_review_service().get_review_detail(review_id)


@router.get("/reviews/{review_id}/status", response_model=ReviewProgressResponse)
def get_review_status(review_id: str) -> ReviewProgressResponse:
    """Return current workflow execution progress."""
    return get_review_service().get_progress(review_id)


@router.get("/reviews/{review_id}/report")
def download_review_report(
    review_id: str,
    download: bool = Query(default=True),
) -> Response:
    """Retrieve or download the structured JSON review report."""
    detail = get_review_service().get_review_detail(review_id)
    report = build_report_export(detail)
    content = json.dumps(report.model_dump(mode="json"), indent=2)
    headers = {}
    if download:
        headers["Content-Disposition"] = f'attachment; filename="invariantx-report-{review_id}.json"'
    return Response(content=content, media_type="application/json", headers=headers)


@router.delete("/reviews/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_review(review_id: str) -> Response:
    """Delete a stored review and its associated findings and execution records."""
    get_review_service().delete_review(review_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/dashboard", response_model=DashboardStatsResponse)
def get_dashboard() -> DashboardStatsResponse:
    """Provide aggregated dashboard statistics from SQLite."""
    return get_review_service().get_dashboard_stats()


@router.get("/examples")
def get_examples() -> List[dict]:
    """Return available synthetic financial demonstration examples."""
    return list_examples()
