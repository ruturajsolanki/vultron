"""Resource Allocation Engine - Matches demand to optimal team composition"""
from ai_delivery_os.models.schemas import (
    DemandUnderstanding,
    ExecutionDecision,
    ExecutionMode,
    ResourceAllocation,
    AllocatedResource,
    ResourceType,
    ProblemType,
    Complexity,
)


# Simulated resource pool
RESOURCE_POOL = [
    {"type": ResourceType.BACKEND_ENGINEER, "name": "Alex Chen", "skills": ["python", "api_development", "cloud_infrastructure", "sql"], "cost_per_day": 800, "available": True},
    {"type": ResourceType.BACKEND_ENGINEER, "name": "Jordan Lee", "skills": ["python", "machine_learning", "data_science"], "cost_per_day": 850, "available": True},
    {"type": ResourceType.FRONTEND_ENGINEER, "name": "Sam Rivera", "skills": ["react", "typescript", "visualization"], "cost_per_day": 750, "available": True},
    {"type": ResourceType.AI_ENGINEER, "name": "Dr. Priya Patel", "skills": ["nlp", "llm", "conversational_ai", "model_training"], "cost_per_day": 1000, "available": True},
    {"type": ResourceType.AI_ENGINEER, "name": "Marcus Johnson", "skills": ["machine_learning", "data_science", "model_training", "python"], "cost_per_day": 950, "available": True},
    {"type": ResourceType.DATA_ENGINEER, "name": "Lisa Wang", "skills": ["data_pipeline", "sql", "cloud_infrastructure", "etl"], "cost_per_day": 800, "available": True},
    {"type": ResourceType.CODE_GENERATOR_AGENT, "name": "CodeGen-v3", "skills": ["python", "api_development", "workflow_automation"], "cost_per_day": 50, "available": True},
    {"type": ResourceType.CHATBOT_BUILDER_AGENT, "name": "ChatBuilder-v2", "skills": ["nlp", "conversational_ai", "llm"], "cost_per_day": 40, "available": True},
    {"type": ResourceType.DATA_ANALYST_AGENT, "name": "DataBot-v1", "skills": ["data_analytics", "sql", "visualization"], "cost_per_day": 30, "available": True},
    {"type": ResourceType.AUTOMATION_AGENT, "name": "AutoFlow-v2", "skills": ["workflow_automation", "rpa", "api_integration"], "cost_per_day": 45, "available": True},
    {"type": ResourceType.PARTNER_VENDOR, "name": "TechPartner Solutions", "skills": ["enterprise", "compliance", "integration"], "cost_per_day": 1500, "available": True},
]


class ResourceAllocationEngine:
    """
    Matches demand requirements to optimal resource combinations.
    
    Allocation strategy:
    - AI Agent mode → primarily AI agents, minimal human oversight
    - Human Team mode → human engineers matched by skill
    - Hybrid → AI agents + human specialists
    - Reuse → minimal team for customization
    """

    def __init__(self):
        self.pool = RESOURCE_POOL.copy()

    def allocate(
        self,
        understanding: DemandUnderstanding,
        decision: ExecutionDecision,
    ) -> ResourceAllocation:
        """Allocate resources based on understanding and execution decision."""
        required_skills = set(understanding.required_skills)
        team = []

        if decision.execution_mode == ExecutionMode.AI_AGENT:
            team = self._allocate_ai_agents(required_skills, understanding)
        elif decision.execution_mode == ExecutionMode.HUMAN_TEAM:
            team = self._allocate_humans(required_skills, understanding)
        elif decision.execution_mode == ExecutionMode.HYBRID:
            team = self._allocate_hybrid(required_skills, understanding)
        elif decision.execution_mode == ExecutionMode.REUSE_EXISTING:
            team = self._allocate_reuse(required_skills, understanding)

        total_cost = sum(r.cost_per_day * r.allocation_percentage for r in team)
        reasoning = self._generate_allocation_reasoning(team, decision, understanding)

        return ResourceAllocation(
            team=team,
            total_daily_cost=total_cost,
            allocation_reasoning=reasoning,
        )

    def _allocate_ai_agents(
        self, required_skills: set, understanding: DemandUnderstanding
    ) -> list[AllocatedResource]:
        team = []
        ai_resources = [r for r in self.pool if "agent" in r["type"].value.lower()]

        for resource in ai_resources:
            skill_match = required_skills.intersection(set(resource["skills"]))
            if skill_match:
                team.append(AllocatedResource(
                    resource_type=resource["type"],
                    name=resource["name"],
                    allocation_percentage=1.0,
                    skills=list(skill_match),
                    cost_per_day=resource["cost_per_day"],
                ))

        # Add one human for oversight if complexity is not low
        if understanding.complexity != "low":
            best_human = self._find_best_human(required_skills)
            if best_human:
                team.append(AllocatedResource(
                    resource_type=best_human["type"],
                    name=best_human["name"],
                    allocation_percentage=0.25,
                    skills=list(required_skills.intersection(set(best_human["skills"]))),
                    cost_per_day=best_human["cost_per_day"],
                ))

        return team if team else self._fallback_allocation(required_skills)

    def _allocate_humans(
        self, required_skills: set, understanding: DemandUnderstanding
    ) -> list[AllocatedResource]:
        team = []
        humans = [r for r in self.pool if "agent" not in r["type"].value.lower() and "partner" not in r["type"].value.lower()]
        covered_skills = set()

        # Greedy skill-coverage allocation
        for resource in sorted(humans, key=lambda r: len(set(r["skills"]).intersection(required_skills)), reverse=True):
            skill_match = required_skills.intersection(set(resource["skills"])) - covered_skills
            if skill_match:
                alloc_pct = min(1.0, len(skill_match) / max(1, len(required_skills)))
                team.append(AllocatedResource(
                    resource_type=resource["type"],
                    name=resource["name"],
                    allocation_percentage=max(0.5, alloc_pct),
                    skills=list(skill_match),
                    cost_per_day=resource["cost_per_day"],
                ))
                covered_skills.update(skill_match)

            if covered_skills >= required_skills:
                break

        return team if team else self._fallback_allocation(required_skills)

    def _allocate_hybrid(
        self, required_skills: set, understanding: DemandUnderstanding
    ) -> list[AllocatedResource]:
        team = []

        # AI agents for automatable tasks
        ai_resources = [r for r in self.pool if "agent" in r["type"].value.lower()]
        for resource in ai_resources:
            skill_match = required_skills.intersection(set(resource["skills"]))
            if skill_match:
                team.append(AllocatedResource(
                    resource_type=resource["type"],
                    name=resource["name"],
                    allocation_percentage=0.8,
                    skills=list(skill_match),
                    cost_per_day=resource["cost_per_day"],
                ))

        # Human specialists for complex/novel parts
        best_humans = self._find_top_humans(required_skills, n=2)
        for human in best_humans:
            skill_match = required_skills.intersection(set(human["skills"]))
            team.append(AllocatedResource(
                resource_type=human["type"],
                name=human["name"],
                allocation_percentage=0.6,
                skills=list(skill_match),
                cost_per_day=human["cost_per_day"],
            ))

        return team if team else self._fallback_allocation(required_skills)

    def _allocate_reuse(
        self, required_skills: set, understanding: DemandUnderstanding
    ) -> list[AllocatedResource]:
        # Minimal team for customization
        best_human = self._find_best_human(required_skills)
        team = []
        if best_human:
            team.append(AllocatedResource(
                resource_type=best_human["type"],
                name=best_human["name"],
                allocation_percentage=0.5,
                skills=list(required_skills.intersection(set(best_human["skills"]))),
                cost_per_day=best_human["cost_per_day"],
            ))

        # Add an AI agent for adaptation
        ai_resources = [r for r in self.pool if "agent" in r["type"].value.lower()]
        if ai_resources:
            team.append(AllocatedResource(
                resource_type=ai_resources[0]["type"],
                name=ai_resources[0]["name"],
                allocation_percentage=0.5,
                skills=ai_resources[0]["skills"][:2],
                cost_per_day=ai_resources[0]["cost_per_day"],
            ))

        return team if team else self._fallback_allocation(required_skills)

    def _find_best_human(self, required_skills: set) -> dict | None:
        humans = [r for r in self.pool if "agent" not in r["type"].value.lower() and "partner" not in r["type"].value.lower()]
        if not humans:
            return None
        return max(humans, key=lambda r: len(set(r["skills"]).intersection(required_skills)))

    def _find_top_humans(self, required_skills: set, n: int = 2) -> list[dict]:
        humans = [r for r in self.pool if "agent" not in r["type"].value.lower() and "partner" not in r["type"].value.lower()]
        scored = sorted(humans, key=lambda r: len(set(r["skills"]).intersection(required_skills)), reverse=True)
        return scored[:n]

    def _fallback_allocation(self, required_skills: set) -> list[AllocatedResource]:
        return [AllocatedResource(
            resource_type=ResourceType.BACKEND_ENGINEER,
            name="Alex Chen",
            allocation_percentage=1.0,
            skills=["python"],
            cost_per_day=800,
        )]

    def _generate_allocation_reasoning(
        self,
        team: list[AllocatedResource],
        decision: ExecutionDecision,
        understanding: DemandUnderstanding,
    ) -> str:
        human_count = sum(1 for r in team if "agent" not in r.resource_type.value.lower())
        ai_count = sum(1 for r in team if "agent" in r.resource_type.value.lower())

        parts = [f"Allocated {len(team)} resources ({human_count} human, {ai_count} AI)"]
        parts.append(f"for {decision.execution_mode.value} execution mode.")
        parts.append(f"Skills covered: {', '.join(understanding.required_skills[:5])}.")

        if ai_count > 0:
            parts.append(f"AI agents reduce cost by ~{ai_count * 20}%.")

        return " ".join(parts)
