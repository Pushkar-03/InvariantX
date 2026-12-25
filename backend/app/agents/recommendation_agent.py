"""Recommendation Agent — generates advisory remediation and unit test suggestions."""

import json
from typing import Dict, List, Tuple

from app.llm.provider import LLMProvider
from app.schemas.code_context import CodeContext
from app.schemas.finding import (
    Finding,
    RecommendationAgentResponse,
    RecommendationDetail,
    VerificationStatus,
)

RECOMMENDATION_SYSTEM_PROMPT = """You are the InvariantX Recommendation Agent.
Your responsibility is to consume consolidated code review findings and generate clear,
advisory engineering recommendations for each finding.

For each finding_id, provide:
- engineering_issue: why the pattern is problematic
- defensive_improvement: concrete defensive coding fix
- refactoring_suggestion: maintainability or structural improvement
- corrective_example: a small, focused Python snippet illustrating the fix (or null)
- unit_test_scenarios: list of 1-3 concrete pytest test scenarios to verify the fix
- expected_benefit: expected security, reliability, or maintainability benefit

Strict Rules:
1. Do NOT claim that recommendations are verified or tested. They are advisory proposals.
2. Do NOT fabricate findings; only address the provided finding_id values.
3. Return ONLY valid JSON matching this exact schema:
{
  "summary": "concise 1-2 sentence remediation summary",
  "recommendations": [
    {
      "finding_id": "CQ-001",
      "engineering_issue": "...",
      "defensive_improvement": "...",
      "refactoring_suggestion": "...",
      "corrective_example": "def example(): ...",
      "unit_test_scenarios": ["Test that ..."],
      "expected_benefit": "..."
    }
  ]
}
"""


class RecommendationAgent:
    """Specialized agent that produces advisory remediation for consolidated findings."""

    name = "Recommendation Agent"

    def __init__(self, llm_provider: LLMProvider) -> None:
        self.llm_provider = llm_provider

    async def run(
        self,
        code_context: CodeContext,
        findings: List[Finding],
    ) -> Tuple[str, List[Finding]]:
        if not findings:
            return "No findings required recommendations.", findings

        compact_findings = [
            {
                "finding_id": f.finding_id,
                "title": f.title,
                "category": f.category,
                "priority": f.priority.value,
                "description": f.description,
                "start_line": f.start_line,
                "end_line": f.end_line,
                "supporting_evidence": f.supporting_evidence,
                "relevant_business_requirement": f.relevant_business_requirement,
            }
            for f in findings[:25]
        ]

        user_prompt = (
            f"Module: {code_context.filename}\n\n"
            "### CONSOLIDATED FINDINGS\n"
            f"```json\n{json.dumps(compact_findings, indent=2)}\n```"
        )

        response = await self.llm_provider.generate_structured(
            system_prompt=RECOMMENDATION_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=RecommendationAgentResponse,
        )

        rec_map: Dict[str, RecommendationDetail] = {}
        for item in response.recommendations:
            rec_map[item.finding_id] = RecommendationDetail(
                engineering_issue=item.engineering_issue.strip(),
                defensive_improvement=item.defensive_improvement.strip(),
                refactoring_suggestion=item.refactoring_suggestion.strip(),
                corrective_example=item.corrective_example,
                unit_test_scenarios=item.unit_test_scenarios,
                expected_benefit=item.expected_benefit.strip(),
                verification_label="Unverified (Advisory LLM Recommendation)",
            )

        updated_findings: List[Finding] = []
        for finding in findings:
            rec = rec_map.get(finding.finding_id)
            if rec is not None:
                new_status = (
                    VerificationStatus.NEEDS_CLARIFICATION
                    if finding.verification_status == VerificationStatus.NEEDS_CLARIFICATION
                    else VerificationStatus.RECOMMENDATION_PROPOSED
                )
                updated_findings.append(
                    finding.model_copy(
                        update={
                            "recommendation": rec,
                            "verification_status": new_status,
                        }
                    )
                )
            else:
                updated_findings.append(finding)

        return response.summary, updated_findings
