"""LangGraph multi-agent review workflow orchestrator."""

from datetime import datetime, timezone
from typing import Callable, Dict, List, Optional

from langgraph.graph import END, START, StateGraph

from app.agents.business_rules_agent import BusinessRulesAgent
from app.agents.code_quality_agent import CodeQualityAgent
from app.agents.recommendation_agent import RecommendationAgent
from app.core.exceptions import LLMProviderError
from app.core.logging import get_logger
from app.llm.provider import LLMProvider
from app.parsers.python_parser import PythonASTParser
from app.schemas.finding import Finding, FindingPriority
from app.schemas.review import AgentExecutionStatus, ReviewStatus, StageState
from app.workflows.state import ReviewWorkflowState

logger = get_logger(__name__)

ProgressCallback = Callable[[str, str, Dict[str, AgentExecutionStatus], List[str]], None]

LIFECYCLE_STAGES = [
    "Validating Input",
    "Parsing Source Code",
    "Extracting Code Context",
    "Running Code Quality Agent",
    "Running Business Rules Agent",
    "Consolidating Observations",
    "Generating Recommendations",
    "Saving Report",
    "Review Completed",
]


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def build_initial_stage_statuses() -> Dict[str, AgentExecutionStatus]:
    """Initialize all 9 lifecycle stages in Pending state."""
    return {
        stage: AgentExecutionStatus(agent_name=stage, status=StageState.PENDING)
        for stage in LIFECYCLE_STAGES
    }


def _priority_rank(priority: FindingPriority) -> int:
    order = {
        FindingPriority.HIGH: 0,
        FindingPriority.MEDIUM: 1,
        FindingPriority.LOW: 2,
        FindingPriority.INFORMATIONAL: 3,
    }
    return order.get(priority, 4)


def _consolidate(quality: List[Finding], business: List[Finding]) -> List[Finding]:
    """Deterministically deduplicate and merge findings from independent agents."""
    merged: List[Finding] = []
    seen_keys: set[tuple[str, Optional[int], str]] = set()

    for finding in [*quality, *business]:
        norm_title = finding.title.strip().lower()
        key = (norm_title, finding.start_line, finding.category.strip().lower())
        if key in seen_keys:
            continue
        seen_keys.add(key)
        merged.append(finding)

    merged.sort(key=lambda f: (_priority_rank(f.priority), f.start_line or 999999))

    reindexed: List[Finding] = []
    for idx, finding in enumerate(merged, start=1):
        reindexed.append(finding.model_copy(update={"finding_id": f"FND-{idx:03d}"}))
    return reindexed


class ReviewOrchestrator:
    """Bounded LangGraph orchestrator coordinating AST parsing and specialized agents."""

    def __init__(
        self,
        llm_provider: LLMProvider,
        parser: Optional[PythonASTParser] = None,
    ) -> None:
        self.llm_provider = llm_provider
        self.parser = parser or PythonASTParser()
        self.code_quality_agent = CodeQualityAgent(llm_provider)
        self.business_rules_agent = BusinessRulesAgent(llm_provider)
        self.recommendation_agent = RecommendationAgent(llm_provider)

    def _build_graph(self, on_progress: Optional[ProgressCallback] = None):
        def notify(state: ReviewWorkflowState, stage: str) -> None:
            if on_progress:
                on_progress(
                    state["review_id"],
                    stage,
                    state["agent_statuses"],
                    state["errors"],
                )

        def mark_stage(
            state: ReviewWorkflowState,
            stage: str,
            status: StageState,
            started_at: Optional[datetime] = None,
            completed_at: Optional[datetime] = None,
            summary: Optional[str] = None,
            error_message: Optional[str] = None,
        ) -> Dict[str, AgentExecutionStatus]:
            statuses = dict(state["agent_statuses"])
            existing = statuses.get(stage, AgentExecutionStatus(agent_name=stage))
            s_at = started_at or existing.started_at
            c_at = completed_at or existing.completed_at
            duration = existing.execution_duration
            if s_at and c_at:
                duration = round((c_at - s_at).total_seconds(), 3)
            statuses[stage] = AgentExecutionStatus(
                agent_name=stage,
                status=status,
                started_at=s_at,
                completed_at=c_at,
                execution_duration=duration,
                summary=summary or existing.summary,
                error_message=error_message,
            )
            return statuses

        async def parse_and_extract_node(state: ReviewWorkflowState) -> dict:
            t0 = _utcnow()
            statuses = mark_stage(state, "Parsing Source Code", StageState.RUNNING, started_at=t0)
            state_view = {**state, "agent_statuses": statuses}
            notify(state_view, "Parsing Source Code")

            ctx = self.parser.parse(state["source_code"], filename=state["filename"])
            t1 = _utcnow()
            if not ctx.syntax_valid:
                err = ctx.syntax_error or "Invalid Python syntax."
                statuses = mark_stage(
                    {**state, "agent_statuses": statuses},
                    "Parsing Source Code",
                    StageState.FAILED,
                    started_at=t0,
                    completed_at=t1,
                    error_message=err,
                )
                statuses = mark_stage(
                    {**state, "agent_statuses": statuses},
                    "Extracting Code Context",
                    StageState.SKIPPED,
                    summary="Skipped due to syntax error.",
                )
                return {
                    "code_context": ctx,
                    "agent_statuses": statuses,
                    "errors": [*state["errors"], err],
                    "review_status": ReviewStatus.FAILED,
                    "current_stage": "Parsing Source Code",
                }

            statuses = mark_stage(
                {**state, "agent_statuses": statuses},
                "Parsing Source Code",
                StageState.COMPLETED,
                started_at=t0,
                completed_at=t1,
                summary=f"Parsed {ctx.statistics.total_lines} lines of Python.",
            )

            t2 = _utcnow()
            statuses = mark_stage(
                {**state, "agent_statuses": statuses},
                "Extracting Code Context",
                StageState.COMPLETED,
                started_at=t1,
                completed_at=t2,
                summary=(
                    f"Extracted {ctx.statistics.class_count} classes, "
                    f"{ctx.statistics.function_count} functions, "
                    f"{ctx.statistics.method_count} methods."
                ),
            )

            llm_status = await self.llm_provider.check_availability()
            ai_ok = llm_status.available and llm_status.model_installed
            errors = list(state["errors"])
            if not ai_ok:
                errors.append(llm_status.message)

            next_state = {**state, "agent_statuses": statuses, "errors": errors}
            notify(next_state, "Extracting Code Context")
            return {
                "code_context": ctx,
                "agent_statuses": statuses,
                "ai_available": ai_ok,
                "errors": errors,
                "current_stage": "Extracting Code Context",
            }

        async def code_quality_node(state: ReviewWorkflowState) -> dict:
            stage = "Running Code Quality Agent"
            if not state["ai_available"] or not state["code_context"] or not state["code_context"].syntax_valid:
                statuses = mark_stage(
                    state,
                    stage,
                    StageState.SKIPPED,
                    summary="Skipped because local LLM is unavailable or AST parsing failed.",
                )
                notify({**state, "agent_statuses": statuses}, stage)
                return {"agent_statuses": statuses, "current_stage": stage}

            t0 = _utcnow()
            statuses = mark_stage(state, stage, StageState.RUNNING, started_at=t0)
            notify({**state, "agent_statuses": statuses}, stage)

            try:
                summary, findings = await self.code_quality_agent.run(state["code_context"])
                t1 = _utcnow()
                statuses = mark_stage(
                    {**state, "agent_statuses": statuses},
                    stage,
                    StageState.COMPLETED,
                    started_at=t0,
                    completed_at=t1,
                    summary=f"{summary} ({len(findings)} observations)",
                )
                notify({**state, "agent_statuses": statuses}, stage)
                return {"quality_findings": findings, "agent_statuses": statuses, "current_stage": stage}
            except LLMProviderError as exc:
                t1 = _utcnow()
                err = f"Code Quality Agent failed: {exc.detail or exc.message}"
                logger.warning("Code Quality Agent failed", extra={"extra_data": {"review_id": state["review_id"]}})
                statuses = mark_stage(
                    {**state, "agent_statuses": statuses},
                    stage,
                    StageState.FAILED,
                    started_at=t0,
                    completed_at=t1,
                    error_message=err,
                )
                errors = [*state["errors"], err]
                notify({**state, "agent_statuses": statuses, "errors": errors}, stage)
                return {"agent_statuses": statuses, "errors": errors, "current_stage": stage}

        async def business_rules_node(state: ReviewWorkflowState) -> dict:
            stage = "Running Business Rules Agent"
            if not state["ai_available"] or not state["code_context"] or not state["code_context"].syntax_valid:
                statuses = mark_stage(
                    state,
                    stage,
                    StageState.SKIPPED,
                    summary="Skipped because local LLM is unavailable or AST parsing failed.",
                )
                notify({**state, "agent_statuses": statuses}, stage)
                return {"agent_statuses": statuses, "current_stage": stage}

            t0 = _utcnow()
            statuses = mark_stage(state, stage, StageState.RUNNING, started_at=t0)
            notify({**state, "agent_statuses": statuses}, stage)

            try:
                summary, findings = await self.business_rules_agent.run(
                    state["code_context"],
                    state.get("business_requirements"),
                )
                t1 = _utcnow()
                statuses = mark_stage(
                    {**state, "agent_statuses": statuses},
                    stage,
                    StageState.COMPLETED,
                    started_at=t0,
                    completed_at=t1,
                    summary=f"{summary} ({len(findings)} observations)",
                )
                notify({**state, "agent_statuses": statuses}, stage)
                return {"business_rule_findings": findings, "agent_statuses": statuses, "current_stage": stage}
            except LLMProviderError as exc:
                t1 = _utcnow()
                err = f"Business Rules Agent failed: {exc.detail or exc.message}"
                logger.warning("Business Rules Agent failed", extra={"extra_data": {"review_id": state["review_id"]}})
                statuses = mark_stage(
                    {**state, "agent_statuses": statuses},
                    stage,
                    StageState.FAILED,
                    started_at=t0,
                    completed_at=t1,
                    error_message=err,
                )
                errors = [*state["errors"], err]
                notify({**state, "agent_statuses": statuses, "errors": errors}, stage)
                return {"agent_statuses": statuses, "errors": errors, "current_stage": stage}

        async def consolidate_node(state: ReviewWorkflowState) -> dict:
            stage = "Consolidating Observations"
            t0 = _utcnow()
            if not state["code_context"] or not state["code_context"].syntax_valid:
                statuses = mark_stage(state, stage, StageState.SKIPPED, summary="Skipped due to AST failure.")
                return {"agent_statuses": statuses, "current_stage": stage}

            consolidated = _consolidate(state["quality_findings"], state["business_rule_findings"])
            t1 = _utcnow()
            statuses = mark_stage(
                state,
                stage,
                StageState.COMPLETED,
                started_at=t0,
                completed_at=t1,
                summary=f"Consolidated {len(consolidated)} unique observations.",
            )
            notify({**state, "agent_statuses": statuses}, stage)
            return {"consolidated_findings": consolidated, "agent_statuses": statuses, "current_stage": stage}

        async def recommendation_node(state: ReviewWorkflowState) -> dict:
            stage = "Generating Recommendations"
            if not state["ai_available"] or not state["code_context"] or not state["code_context"].syntax_valid:
                statuses = mark_stage(
                    state,
                    stage,
                    StageState.SKIPPED,
                    summary="Skipped because local LLM is unavailable or AST parsing failed.",
                )
                notify({**state, "agent_statuses": statuses}, stage)
                return {"agent_statuses": statuses, "current_stage": stage}

            if not state["consolidated_findings"]:
                t0 = _utcnow()
                statuses = mark_stage(
                    state,
                    stage,
                    StageState.COMPLETED,
                    started_at=t0,
                    completed_at=t0,
                    summary="No findings required recommendations.",
                )
                notify({**state, "agent_statuses": statuses}, stage)
                return {"agent_statuses": statuses, "current_stage": stage}

            t0 = _utcnow()
            statuses = mark_stage(state, stage, StageState.RUNNING, started_at=t0)
            notify({**state, "agent_statuses": statuses}, stage)

            try:
                summary, enriched = await self.recommendation_agent.run(
                    state["code_context"],
                    state["consolidated_findings"],
                )
                t1 = _utcnow()
                recs = {
                    f.finding_id: f.recommendation
                    for f in enriched
                    if f.recommendation is not None
                }
                statuses = mark_stage(
                    {**state, "agent_statuses": statuses},
                    stage,
                    StageState.COMPLETED,
                    started_at=t0,
                    completed_at=t1,
                    summary=summary,
                )
                notify({**state, "agent_statuses": statuses}, stage)
                return {
                    "consolidated_findings": enriched,
                    "recommendations": recs,
                    "agent_statuses": statuses,
                    "current_stage": stage,
                }
            except LLMProviderError as exc:
                t1 = _utcnow()
                err = f"Recommendation Agent failed: {exc.detail or exc.message}"
                statuses = mark_stage(
                    {**state, "agent_statuses": statuses},
                    stage,
                    StageState.FAILED,
                    started_at=t0,
                    completed_at=t1,
                    error_message=err,
                )
                errors = [*state["errors"], err]
                notify({**state, "agent_statuses": statuses, "errors": errors}, stage)
                return {"agent_statuses": statuses, "errors": errors, "current_stage": stage}

        async def finalize_node(state: ReviewWorkflowState) -> dict:
            completed_at = _utcnow()
            statuses = dict(state["agent_statuses"])

            if state["review_status"] == ReviewStatus.FAILED:
                final_status = ReviewStatus.FAILED
            elif not state["ai_available"] or any(
                s.status == StageState.FAILED for s in statuses.values()
            ):
                final_status = ReviewStatus.PARTIALLY_COMPLETED
            else:
                final_status = ReviewStatus.COMPLETED

            return {
                "completed_at": completed_at,
                "review_status": final_status,
                "current_stage": "Saving Report",
            }

        graph = StateGraph(ReviewWorkflowState)
        graph.add_node("parse_and_extract", parse_and_extract_node)
        graph.add_node("code_quality", code_quality_node)
        graph.add_node("business_rules", business_rules_node)
        graph.add_node("consolidate", consolidate_node)
        graph.add_node("recommend", recommendation_node)
        graph.add_node("finalize", finalize_node)

        # Sequential bounded flow avoids loading/running parallel LLM calls on 8GB VRAM GPUs
        graph.add_edge(START, "parse_and_extract")
        graph.add_edge("parse_and_extract", "code_quality")
        graph.add_edge("code_quality", "business_rules")
        graph.add_edge("business_rules", "consolidate")
        graph.add_edge("consolidate", "recommend")
        graph.add_edge("recommend", "finalize")
        graph.add_edge("finalize", END)

        return graph.compile()

    async def execute(
        self,
        review_id: str,
        filename: str,
        source_code: str,
        business_requirements: Optional[str] = None,
        initial_statuses: Optional[Dict[str, AgentExecutionStatus]] = None,
        on_progress: Optional[ProgressCallback] = None,
    ) -> ReviewWorkflowState:
        """Execute the full bounded LangGraph review workflow."""
        statuses = initial_statuses or build_initial_stage_statuses()
        initial_state: ReviewWorkflowState = {
            "review_id": review_id,
            "filename": filename,
            "language": "python",
            "source_code": source_code,
            "business_requirements": business_requirements,
            "code_context": None,
            "quality_findings": [],
            "business_rule_findings": [],
            "consolidated_findings": [],
            "recommendations": {},
            "agent_statuses": statuses,
            "errors": [],
            "started_at": _utcnow(),
            "completed_at": None,
            "review_status": ReviewStatus.RUNNING,
            "ai_available": False,
            "current_stage": "Parsing Source Code",
        }
        compiled = self._build_graph(on_progress=on_progress)
        return await compiled.ainvoke(initial_state)
