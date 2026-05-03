"""Decision Engine - The brain of the system. Determines execution strategy."""
import json
from typing import Optional

from ai_delivery_os.models.schemas import (
    DemandUnderstanding,
    ExecutionDecision,
    ExecutionMode,
    ProjectType,
    Complexity,
    Urgency,
    ProblemType,
)
from ai_delivery_os.config import USE_MOCK_LLM, OPENAI_API_KEY, OPENAI_MODEL


DECISION_PROMPT = """You are a senior delivery architect making execution decisions.

Given this structured demand understanding:
{understanding_json}

And this reuse similarity score (0-1): {reuse_score}

Decide the best execution strategy. Consider:
1. If reuse_score > 0.7, prefer REUSE_EXISTING
2. If complexity is low and standard patterns exist, prefer AI_AGENT
3. If complexity is high with novel requirements, prefer HUMAN_TEAM or HYBRID
4. If urgency is high, factor that into the decision

Return a JSON object with:
- execution_mode: one of [ai_agent, human_team, hybrid, reuse_existing]
- project_type: one of [project, poc, hackathon, partner]
- reasoning: detailed explanation of why this decision was made
- estimated_cost_usd: numeric estimate
- estimated_time_days: integer
- confidence_score: 0.0 to 1.0
- risk_factors: list of risks
- reuse_percentage: 0.0 to 1.0 (how much existing work can be reused)

Return ONLY valid JSON."""


class DecisionEngine:
    """
    Combines rule-based logic with LLM reasoning to decide execution strategy.
    
    Decision matrix:
    - Low complexity + existing patterns → AI Agent
    - Medium complexity + partial reuse → Hybrid  
    - High complexity + novel domain → Human Team
    - High similarity to past projects → Reuse Existing
    """

    def __init__(self):
        self._client = None

    def _get_client(self):
        if self._client is None and not USE_MOCK_LLM:
            from openai import OpenAI
            self._client = OpenAI(api_key=OPENAI_API_KEY)
        return self._client

    def decide(
        self, understanding: DemandUnderstanding, reuse_score: float = 0.0
    ) -> ExecutionDecision:
        """Make execution decision based on understanding and reuse potential."""
        if USE_MOCK_LLM:
            return self._rule_based_decide(understanding, reuse_score)
        return self._llm_decide(understanding, reuse_score)

    def _llm_decide(
        self, understanding: DemandUnderstanding, reuse_score: float
    ) -> ExecutionDecision:
        """Use LLM for nuanced decision-making."""
        client = self._get_client()
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a senior delivery architect. Return only valid JSON."},
                {"role": "user", "content": DECISION_PROMPT.format(
                    understanding_json=understanding.model_dump_json(),
                    reuse_score=reuse_score,
                )},
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
        )
        data = json.loads(response.choices[0].message.content)
        return ExecutionDecision(**data)

    def _rule_based_decide(
        self, understanding: DemandUnderstanding, reuse_score: float
    ) -> ExecutionDecision:
        """
        Rule-based decision logic. Deterministic and explainable.
        
        Priority order:
        1. Reuse check (similarity > 0.7)
        2. Complexity-based routing
        3. Urgency adjustment
        4. Domain-specific overrides
        """

        # Rule 1: High reuse potential
        if reuse_score > 0.7:
            return self._build_reuse_decision(understanding, reuse_score)

        # Rule 2: Complexity-based primary routing
        if understanding.complexity == Complexity.LOW:
            execution_mode = ExecutionMode.AI_AGENT
            base_reasoning = "Low complexity allows full AI automation"
        elif understanding.complexity == Complexity.MEDIUM:
            execution_mode = ExecutionMode.HYBRID
            base_reasoning = "Medium complexity requires human oversight with AI assistance"
        else:
            execution_mode = ExecutionMode.HUMAN_TEAM
            base_reasoning = "High complexity requires experienced human team"

        # Rule 3: Problem type adjustments
        if understanding.problem_type == ProblemType.CHATBOT and understanding.complexity != Complexity.HIGH:
            execution_mode = ExecutionMode.AI_AGENT
            base_reasoning = "Chatbot patterns are well-established for AI agents"

        # Rule 4: Urgency override - if high urgency, prefer faster options
        if understanding.urgency == Urgency.HIGH and execution_mode == ExecutionMode.HUMAN_TEAM:
            execution_mode = ExecutionMode.HYBRID
            base_reasoning += " (upgraded to hybrid due to urgency)"

        # Rule 5: Partial reuse boost
        if reuse_score > 0.4:
            base_reasoning += f" with {int(reuse_score * 100)}% reuse from similar projects"

        project_type = self._determine_project_type(understanding)
        cost = self._estimate_cost(understanding, execution_mode)
        time = self._estimate_time(understanding, execution_mode, reuse_score)
        confidence = self._calculate_confidence(understanding, reuse_score)
        risks = self._identify_risks(understanding, execution_mode)

        return ExecutionDecision(
            execution_mode=execution_mode,
            project_type=project_type,
            reasoning=base_reasoning,
            estimated_cost_usd=cost,
            estimated_time_days=time,
            confidence_score=confidence,
            risk_factors=risks,
            reuse_percentage=reuse_score,
        )

    def _build_reuse_decision(
        self, understanding: DemandUnderstanding, reuse_score: float
    ) -> ExecutionDecision:
        return ExecutionDecision(
            execution_mode=ExecutionMode.REUSE_EXISTING,
            project_type=ProjectType.POC,
            reasoning=f"High similarity ({int(reuse_score*100)}%) to existing solution found. "
                      f"Recommending reuse with customization to reduce cost by ~{int(reuse_score*50)}%",
            estimated_cost_usd=self._estimate_cost(understanding, ExecutionMode.REUSE_EXISTING) * (1 - reuse_score * 0.5),
            estimated_time_days=max(5, int(understanding.estimated_scope_days * (1 - reuse_score * 0.6))),
            confidence_score=min(0.95, reuse_score + 0.1),
            risk_factors=["Customization may reveal gaps", "Original solution may need updates"],
            reuse_percentage=reuse_score,
        )

    def _determine_project_type(self, understanding: DemandUnderstanding) -> ProjectType:
        if understanding.estimated_scope_days <= 7:
            return ProjectType.HACKATHON
        if understanding.estimated_scope_days <= 21:
            return ProjectType.POC
        if understanding.complexity == Complexity.HIGH:
            return ProjectType.PROJECT
        return ProjectType.POC

    def _estimate_cost(self, understanding: DemandUnderstanding, mode: ExecutionMode) -> float:
        base_daily_rates = {
            ExecutionMode.AI_AGENT: 200,
            ExecutionMode.HUMAN_TEAM: 2000,
            ExecutionMode.HYBRID: 1200,
            ExecutionMode.REUSE_EXISTING: 500,
        }
        daily_rate = base_daily_rates[mode]
        return daily_rate * understanding.estimated_scope_days

    def _estimate_time(
        self, understanding: DemandUnderstanding, mode: ExecutionMode, reuse_score: float
    ) -> int:
        base_days = understanding.estimated_scope_days
        mode_multipliers = {
            ExecutionMode.AI_AGENT: 0.5,
            ExecutionMode.HUMAN_TEAM: 1.0,
            ExecutionMode.HYBRID: 0.7,
            ExecutionMode.REUSE_EXISTING: 0.3,
        }
        adjusted = base_days * mode_multipliers[mode]
        if reuse_score > 0:
            adjusted *= (1 - reuse_score * 0.3)
        return max(3, int(adjusted))

    def _calculate_confidence(self, understanding: DemandUnderstanding, reuse_score: float) -> float:
        base = 0.7
        if understanding.complexity == Complexity.LOW:
            base += 0.15
        elif understanding.complexity == Complexity.HIGH:
            base -= 0.15
        base += reuse_score * 0.1
        return min(0.95, max(0.3, base))

    def _identify_risks(self, understanding: DemandUnderstanding, mode: ExecutionMode) -> list[str]:
        risks = []
        if understanding.complexity == Complexity.HIGH:
            risks.append("High complexity may lead to scope creep")
        if understanding.urgency == Urgency.HIGH:
            risks.append("Tight timeline increases delivery risk")
        if mode == ExecutionMode.AI_AGENT:
            risks.append("AI agent may need human review for edge cases")
        if len(understanding.required_skills) > 4:
            risks.append("Multiple skill requirements may cause resource bottleneck")
        if not risks:
            risks.append("Standard delivery risk")
        return risks
