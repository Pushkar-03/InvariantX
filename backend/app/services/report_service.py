"""Service for building structured review summaries and downloadable JSON reports."""

from collections import Counter
from datetime import datetime, timezone
from typing import List

from app.schemas.finding import Finding
from app.schemas.review import (
    ReviewDetailResponse,
    ReviewReportExport,
    ReviewStatus,
    ReviewSummary,
)


def build_review_summary(
    findings: List[Finding],
    ai_available: bool,
    errors: List[str],
    status: ReviewStatus,
) -> ReviewSummary:
    """Summarize findings by priority and category with explicit limitations."""
    by_priority = dict(Counter(f.priority.value for f in findings))
    by_category = dict(Counter(f.category for f in findings))

    limitations: List[str] = [
        "Static analysis only: submitted code was not executed.",
        "AI-generated findings and recommendations are advisory and require independent verification.",
    ]
    if not ai_available:
        limitations.append(
            "Configured LLM provider was unavailable or not configured; AI agent stages were skipped."
        )
    if errors:
        limitations.extend(errors)

    if status == ReviewStatus.FAILED:
        overview = "Review failed during input parsing. See analysis limitations for details."
    elif not ai_available:
        overview = (
            "Partial review completed: deterministic AST structure extracted, "
            "but AI reasoning agents were skipped because the configured LLM provider was unavailable."
        )
    elif not findings:
        overview = "Review completed with 0 observations identified."
    else:
        overview = (
            f"Review completed with {len(findings)} structured observation(s) "
            f"across {len(by_category)} category/categories."
        )

    return ReviewSummary(
        overview=overview,
        total_observations=len(findings),
        observations_by_priority=by_priority,
        observations_by_category=by_category,
        ai_analysis_available=ai_available,
        analysis_limitations=limitations,
    )


def build_report_export(detail: ReviewDetailResponse) -> ReviewReportExport:
    """Convert a persisted ReviewDetailResponse into a downloadable JSON report."""
    summary = detail.review_summary or ReviewSummary(
        overview="No summary available.",
        total_observations=len(detail.findings),
    )
    return ReviewReportExport(
        generated_at=datetime.now(timezone.utc),
        review_id=detail.id,
        filename=detail.filename,
        language=detail.language,
        status=detail.status,
        processing_duration_seconds=detail.processing_duration,
        review_summary=summary,
        code_statistics=detail.code_statistics,
        findings=detail.findings,
        agent_executions=detail.agent_executions,
    )
