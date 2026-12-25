"""Typed shared workflow state for the LangGraph review orchestrator."""

from datetime import datetime
from typing import Dict, List, Optional, TypedDict

from app.schemas.code_context import CodeContext
from app.schemas.finding import Finding, RecommendationDetail
from app.schemas.review import AgentExecutionStatus, ReviewStatus


class ReviewWorkflowState(TypedDict):
    """Shared state passed between LangGraph nodes.

    Each independent agent writes to its own dedicated field
    (quality_findings vs business_rule_findings) to prevent overwrites.
    """

    review_id: str
    filename: str
    language: str
    source_code: str
    business_requirements: Optional[str]
    code_context: Optional[CodeContext]
    quality_findings: List[Finding]
    business_rule_findings: List[Finding]
    consolidated_findings: List[Finding]
    recommendations: Dict[str, RecommendationDetail]
    agent_statuses: Dict[str, AgentExecutionStatus]
    errors: List[str]
    started_at: datetime
    completed_at: Optional[datetime]
    review_status: ReviewStatus
    ai_available: bool
    current_stage: str
