"""SQLite repository for Reviews, Findings, and Agent Executions."""

from collections import Counter
from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy import desc
from sqlalchemy.orm import Session, joinedload

from app.database.models import AgentExecutionModel, FindingModel, ReviewModel
from app.schemas.code_context import CodeContext, CodeStatistics
from app.schemas.finding import Finding, FindingPriority, RecommendationDetail, VerificationStatus
from app.schemas.review import (
    AgentExecutionStatus,
    DashboardStatsResponse,
    ReviewDetailResponse,
    ReviewListItem,
    ReviewStatus,
    ReviewSummary,
    StageState,
)


class ReviewRepository:
    """Data access layer for persisted code reviews."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_review_stub(
        self,
        review_id: str,
        filename: str,
        business_requirements: Optional[str],
        created_at: datetime,
    ) -> ReviewModel:
        review = ReviewModel(
            id=review_id,
            filename=filename,
            language="python",
            status=ReviewStatus.RUNNING.value,
            created_at=created_at,
            business_requirements=business_requirements,
        )
        self.db.add(review)
        self.db.commit()
        self.db.refresh(review)
        return review

    def save_completed_review(
        self,
        review_id: str,
        status: ReviewStatus,
        completed_at: datetime,
        processing_duration: float,
        code_context: Optional[CodeContext],
        review_summary: ReviewSummary,
        findings: List[Finding],
        agent_executions: List[AgentExecutionStatus],
    ) -> ReviewModel:
        review = self.db.query(ReviewModel).filter(ReviewModel.id == review_id).first()
        if not review:
            raise ValueError(f"Review '{review_id}' not found in database.")

        review.status = status.value
        review.completed_at = completed_at
        review.processing_duration = processing_duration
        review.code_statistics = (
            code_context.model_dump() if code_context is not None else None
        )
        review.review_summary = review_summary.model_dump()

        # Replace findings and agent executions cleanly
        review.findings.clear()
        for f in findings:
            review.findings.append(
                FindingModel(
                    id=f"{review_id}:{f.finding_id}",
                    review_id=review_id,
                    title=f.title,
                    category=f.category,
                    priority=f.priority.value,
                    description=f.description,
                    start_line=f.start_line,
                    end_line=f.end_line,
                    evidence=f.supporting_evidence,
                    recommendation=f.recommendation.model_dump() if f.recommendation else None,
                    verification_status=f.verification_status.value,
                    relevant_requirement=f.relevant_business_requirement,
                )
            )

        review.agent_executions.clear()
        for ag in agent_executions:
            review.agent_executions.append(
                AgentExecutionModel(
                    review_id=review_id,
                    agent_name=ag.agent_name,
                    status=ag.status.value,
                    started_at=ag.started_at,
                    completed_at=ag.completed_at,
                    execution_duration=ag.execution_duration,
                    error_message=ag.error_message,
                    summary=ag.summary,
                )
            )

        self.db.commit()
        self.db.refresh(review)
        return review

    def list_reviews(
        self,
        search: Optional[str] = None,
        status_filter: Optional[str] = None,
    ) -> List[ReviewListItem]:
        query = self.db.query(ReviewModel).options(joinedload(ReviewModel.findings))
        if search:
            query = query.filter(ReviewModel.filename.ilike(f"%{search.strip()}%"))
        if status_filter and status_filter != "all":
            query = query.filter(ReviewModel.status == status_filter)

        rows = query.order_by(desc(ReviewModel.created_at)).all()
        items: List[ReviewListItem] = []
        for row in rows:
            high_count = sum(
                1 for f in row.findings if f.priority == FindingPriority.HIGH.value
            )
            items.append(
                ReviewListItem(
                    id=row.id,
                    filename=row.filename,
                    language=row.language,
                    status=ReviewStatus(row.status),
                    created_at=row.created_at,
                    completed_at=row.completed_at,
                    processing_duration=row.processing_duration,
                    total_observations=len(row.findings),
                    high_priority_count=high_count,
                )
            )
        return items

    def get_review_detail(self, review_id: str) -> Optional[ReviewDetailResponse]:
        row = (
            self.db.query(ReviewModel)
            .options(
                joinedload(ReviewModel.findings),
                joinedload(ReviewModel.agent_executions),
            )
            .filter(ReviewModel.id == review_id)
            .first()
        )
        if not row:
            return None

        code_context = None
        code_stats = None
        if row.code_statistics:
            if "statistics" in row.code_statistics:
                code_context = CodeContext.model_validate(row.code_statistics)
                code_stats = code_context.statistics
            else:
                code_stats = CodeStatistics.model_validate(row.code_statistics)

        summary = (
            ReviewSummary.model_validate(row.review_summary)
            if row.review_summary
            else None
        )

        findings: List[Finding] = []
        for f in row.findings:
            short_id = f.id.split(":", 1)[1] if ":" in f.id else f.id
            rec = (
                RecommendationDetail.model_validate(f.recommendation)
                if f.recommendation
                else None
            )
            findings.append(
                Finding(
                    finding_id=short_id,
                    title=f.title,
                    category=f.category,
                    priority=FindingPriority(f.priority),
                    description=f.description,
                    filename=row.filename,
                    start_line=f.start_line,
                    end_line=f.end_line,
                    supporting_evidence=f.evidence or "",
                    relevant_business_requirement=f.relevant_requirement,
                    recommendation=rec,
                    verification_status=VerificationStatus(f.verification_status),
                    source_agent="Consolidated",
                )
            )

        executions = [
            AgentExecutionStatus(
                agent_name=ex.agent_name,
                status=StageState(ex.status),
                started_at=ex.started_at,
                completed_at=ex.completed_at,
                execution_duration=ex.execution_duration,
                error_message=ex.error_message,
                summary=ex.summary,
            )
            for ex in row.agent_executions
        ]

        return ReviewDetailResponse(
            id=row.id,
            filename=row.filename,
            language=row.language,
            status=ReviewStatus(row.status),
            created_at=row.created_at,
            completed_at=row.completed_at,
            processing_duration=row.processing_duration,
            business_requirements=row.business_requirements,
            code_statistics=code_stats,
            code_context=code_context,
            review_summary=summary,
            findings=findings,
            agent_executions=executions,
        )

    def delete_review(self, review_id: str) -> bool:
        row = self.db.query(ReviewModel).filter(ReviewModel.id == review_id).first()
        if not row:
            return False
        self.db.delete(row)
        self.db.commit()
        return True

    def get_dashboard_stats(self) -> DashboardStatsResponse:
        rows = (
            self.db.query(ReviewModel)
            .options(joinedload(ReviewModel.findings))
            .order_by(desc(ReviewModel.created_at))
            .all()
        )
        total_reviews = len(rows)
        completed_reviews = sum(
            1 for r in rows if r.status == ReviewStatus.COMPLETED.value
        )
        all_findings = [f for r in rows for f in r.findings]
        total_observations = len(all_findings)

        reviews_requiring_attention = sum(
            1
            for r in rows
            if r.status in (ReviewStatus.FAILED.value, ReviewStatus.PARTIALLY_COMPLETED.value)
            or any(f.priority == FindingPriority.HIGH.value for f in r.findings)
        )

        priority_counts = Counter(f.priority for f in all_findings)
        category_counts = Counter(f.category for f in all_findings)

        recent_items: List[ReviewListItem] = []
        for row in rows[:5]:
            high_count = sum(
                1 for f in row.findings if f.priority == FindingPriority.HIGH.value
            )
            recent_items.append(
                ReviewListItem(
                    id=row.id,
                    filename=row.filename,
                    language=row.language,
                    status=ReviewStatus(row.status),
                    created_at=row.created_at,
                    completed_at=row.completed_at,
                    processing_duration=row.processing_duration,
                    total_observations=len(row.findings),
                    high_priority_count=high_count,
                )
            )

        return DashboardStatsResponse(
            total_reviews=total_reviews,
            completed_reviews=completed_reviews,
            total_observations=total_observations,
            reviews_requiring_attention=reviews_requiring_attention,
            priority_distribution=dict(priority_counts),
            category_distribution=dict(category_counts),
            recent_reviews=recent_items,
        )
