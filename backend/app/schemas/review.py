"""Structured Pydantic schemas for reviews, workflow status, and reports."""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from pydantic import BaseModel, Field

from app.schemas.code_context import CodeContext, CodeStatistics
from app.schemas.finding import Finding


class StageState(str, Enum):
    PENDING = "Pending"
    RUNNING = "Running"
    COMPLETED = "Completed"
    FAILED = "Failed"
    SKIPPED = "Skipped"


class ReviewStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    PARTIALLY_COMPLETED = "partially_completed"
    FAILED = "failed"


class ReviewCreateRequest(BaseModel):
    filename: str = Field(default="submitted_code.py", max_length=255)
    source_code: str
    business_requirements: Optional[str] = None


class AgentExecutionStatus(BaseModel):
    agent_name: str
    status: StageState = StageState.PENDING
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    execution_duration: Optional[float] = None
    error_message: Optional[str] = None
    summary: Optional[str] = None


class ReviewProgressResponse(BaseModel):
    review_id: str
    review_status: ReviewStatus
    current_stage: str
    stages: List[AgentExecutionStatus] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)


class ReviewSummary(BaseModel):
    overview: str
    total_observations: int = 0
    observations_by_priority: Dict[str, int] = Field(default_factory=dict)
    observations_by_category: Dict[str, int] = Field(default_factory=dict)
    ai_analysis_available: bool = True
    analysis_limitations: List[str] = Field(default_factory=list)


class ReviewDetailResponse(BaseModel):
    id: str
    filename: str
    language: str = "python"
    status: ReviewStatus
    created_at: datetime
    completed_at: Optional[datetime] = None
    processing_duration: Optional[float] = None
    business_requirements: Optional[str] = None
    code_statistics: Optional[CodeStatistics] = None
    code_context: Optional[CodeContext] = None
    review_summary: Optional[ReviewSummary] = None
    findings: List[Finding] = Field(default_factory=list)
    agent_executions: List[AgentExecutionStatus] = Field(default_factory=list)


class ReviewListItem(BaseModel):
    id: str
    filename: str
    language: str
    status: ReviewStatus
    created_at: datetime
    completed_at: Optional[datetime] = None
    processing_duration: Optional[float] = None
    total_observations: int = 0
    high_priority_count: int = 0


class DashboardStatsResponse(BaseModel):
    total_reviews: int = 0
    completed_reviews: int = 0
    total_observations: int = 0
    reviews_requiring_attention: int = 0
    priority_distribution: Dict[str, int] = Field(default_factory=dict)
    category_distribution: Dict[str, int] = Field(default_factory=dict)
    recent_reviews: List[ReviewListItem] = Field(default_factory=list)


class ReviewReportExport(BaseModel):
    """Downloadable JSON report format."""

    report_version: str = "1.0.0"
    generated_at: datetime
    review_id: str
    filename: str
    language: str
    status: ReviewStatus
    processing_duration_seconds: Optional[float] = None
    review_summary: ReviewSummary
    code_statistics: Optional[CodeStatistics] = None
    findings: List[Finding] = Field(default_factory=list)
    agent_executions: List[AgentExecutionStatus] = Field(default_factory=list)
