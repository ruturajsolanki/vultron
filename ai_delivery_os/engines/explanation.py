"""Explanation Layer - Generates human-readable reasoning for all decisions"""
from ai_delivery_os.models.schemas import (
    DemandUnderstanding,
    ExecutionDecision,
    ResourceAllocation,
    ExecutionState,
    RebalancingEvent,
    ExecutionMode,
)
from ai_delivery_os.config import USE_MOCK_LLM, OPENAI_API_KEY, OPENAI_MODEL


EXPLANATION_PROMPT = """You are explaining AI system decisions to a non-technical stakeholder.

Given:
- Demand: {demand_summary}
- Decision: {execution_mode} with confidence {confidence}
- Team size: {team_size} resources
- Estimated cost: ${cost}
- Estimated time: {time} days
- Rebalancing occurred: {rebalanced}

Generate a clear, concise 2-3 sentence explanation of:
1. WHY this execution approach was chosen
2. What the expected outcome is
3. Any cost/time savings achieved

Be specific with numbers and reasoning."""


class ExplanationEngine:
    """
    Generates comprehensive explanations for every decision made by the system.
    Critical for transparency and trust.
    """

    def __init__(self):
        self._client = None

    def _get_client(self):
        if self._client is None and not USE_MOCK_LLM:
            from openai import OpenAI
            self._client = OpenAI(api_key=OPENAI_API_KEY)
        return self._client

    def generate_final_explanation(
        self,
        understanding: DemandUnderstanding,
        decision: ExecutionDecision,
        allocation: ResourceAllocation,
        execution: ExecutionState,
        rebalancing: RebalancingEvent | None,
    ) -> str:
        """Generate a comprehensive explanation of the entire pipeline decision."""
        if USE_MOCK_LLM:
            return self._rule_based_explanation(
                understanding, decision, allocation, execution, rebalancing
            )
        return self._llm_explanation(
            understanding, decision, allocation, execution, rebalancing
        )

    def _llm_explanation(
        self,
        understanding: DemandUnderstanding,
        decision: ExecutionDecision,
        allocation: ResourceAllocation,
        execution: ExecutionState,
        rebalancing: RebalancingEvent | None,
    ) -> str:
        client = self._get_client()
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You explain AI system decisions clearly and concisely."},
                {"role": "user", "content": EXPLANATION_PROMPT.format(
                    demand_summary=understanding.summary,
                    execution_mode=decision.execution_mode.value,
                    confidence=f"{decision.confidence_score:.0%}",
                    team_size=len(allocation.team),
                    cost=f"{decision.estimated_cost_usd:,.0f}",
                    time=decision.estimated_time_days,
                    rebalanced="Yes" if rebalancing else "No",
                )},
            ],
            temperature=0.4,
        )
        return response.choices[0].message.content

    def _rule_based_explanation(
        self,
        understanding: DemandUnderstanding,
        decision: ExecutionDecision,
        allocation: ResourceAllocation,
        execution: ExecutionState,
        rebalancing: RebalancingEvent | None,
    ) -> str:
        """Generate structured explanation without LLM."""
        parts = []

        # Decision explanation
        mode_explanations = {
            ExecutionMode.AI_AGENT: (
                f"AI Agent execution was chosen because the {understanding.problem_type.value} "
                f"solution has {understanding.complexity.value} complexity and well-established patterns exist. "
                f"This reduces cost by ~60% compared to full human team delivery."
            ),
            ExecutionMode.HUMAN_TEAM: (
                f"Human team execution was selected due to {understanding.complexity.value} complexity "
                f"and the need for {', '.join(understanding.required_skills[:3])} expertise. "
                f"Novel requirements in {understanding.domain.value} domain require experienced judgment."
            ),
            ExecutionMode.HYBRID: (
                f"Hybrid execution combines AI agents for routine tasks with human specialists "
                f"for {understanding.complexity.value}-complexity {understanding.domain.value} requirements. "
                f"This balances speed (AI) with quality (human oversight)."
            ),
            ExecutionMode.REUSE_EXISTING: (
                f"Reuse strategy selected - {int(decision.reuse_percentage * 100)}% of an existing "
                f"similar solution can be adapted. This reduces delivery time by "
                f"~{int(decision.reuse_percentage * 60)}% and cost by ~{int(decision.reuse_percentage * 50)}%."
            ),
        }
        parts.append(mode_explanations[decision.execution_mode])

        # Resource explanation
        ai_count = sum(1 for r in allocation.team if "agent" in r.resource_type.value.lower())
        human_count = len(allocation.team) - ai_count
        parts.append(
            f"\nTeam: {len(allocation.team)} resources allocated ({human_count} human, {ai_count} AI). "
            f"Daily burn rate: ${allocation.total_daily_cost:,.0f}. "
            f"Total estimated cost: ${decision.estimated_cost_usd:,.0f} over {decision.estimated_time_days} days."
        )

        # Confidence and risk
        parts.append(
            f"\nConfidence: {decision.confidence_score:.0%}. "
            f"Key risks: {'; '.join(decision.risk_factors[:2])}."
        )

        # Rebalancing explanation
        if rebalancing:
            parts.append(
                f"\nAdaptive Rebalancing: System detected issues during execution and "
                f"automatically applied {len(rebalancing.actions)} corrective action(s). "
                f"{rebalancing.explanation.split(chr(10))[-1] if rebalancing.explanation else ''}"
            )

        return "\n".join(parts)
