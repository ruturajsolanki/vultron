"""Main Pipeline Orchestrator - Coordinates all engines end-to-end"""
from ai_delivery_os.models.schemas import PipelineResult, RebalancingEvent
from ai_delivery_os.engines.ingestion import DemandIngestionEngine
from ai_delivery_os.engines.understanding import AIUnderstandingEngine
from ai_delivery_os.engines.decision import DecisionEngine
from ai_delivery_os.engines.allocation import ResourceAllocationEngine
from ai_delivery_os.engines.execution import ExecutionSimulator
from ai_delivery_os.engines.monitoring import MonitoringEngine
from ai_delivery_os.engines.explanation import ExplanationEngine
from ai_delivery_os.engines.vector_store import VectorStoreEngine


class DeliveryPipeline:
    """
    Orchestrates the full demand-to-delivery pipeline.
    Each step feeds into the next, creating a chain of intelligent decisions.
    """

    def __init__(self):
        self.ingestion = DemandIngestionEngine()
        self.understanding = AIUnderstandingEngine()
        self.decision = DecisionEngine()
        self.allocation = ResourceAllocationEngine()
        self.execution = ExecutionSimulator()
        self.monitoring = MonitoringEngine()
        self.explanation = ExplanationEngine()
        self.vector_store = VectorStoreEngine()

    def run(self, demand_text: str, simulate_days: int = 5) -> PipelineResult:
        """Execute the full pipeline from raw demand to final result."""

        # Step 1: Ingest
        ingested = self.ingestion.ingest(demand_text)

        # Step 2: Understand
        understanding = self.understanding.analyze(demand_text)

        # Step 3: Check for reuse potential
        reuse_score = self.vector_store.get_reuse_score(demand_text)

        # Step 4: Decide execution strategy
        decision = self.decision.decide(understanding, reuse_score)

        # Step 5: Allocate resources
        allocation = self.allocation.allocate(understanding, decision)

        # Step 6: Create and simulate execution
        exec_state = self.execution.create_execution_plan(understanding, decision, allocation)
        exec_state = self.execution.simulate_progress(exec_state, days_elapsed=simulate_days)

        # Step 7: Monitor and rebalance
        rebalancing = self.monitoring.check_and_rebalance(exec_state, allocation)

        # Step 8: Generate explanation
        final_explanation = self.explanation.generate_final_explanation(
            understanding, decision, allocation, exec_state, rebalancing
        )

        return PipelineResult(
            demand_id=ingested["demand_id"],
            original_input=demand_text,
            understanding=understanding,
            decision=decision,
            allocation=allocation,
            execution=exec_state,
            rebalancing=rebalancing,
            final_explanation=final_explanation,
        )

    def run_step_by_step(self, demand_text: str, simulate_days: int = 5) -> dict:
        """
        Run pipeline returning intermediate results for each step.
        Useful for demos and the API.
        """
        steps = {}

        # Step 1
        ingested = self.ingestion.ingest(demand_text)
        steps["ingestion"] = ingested

        # Step 2
        understanding = self.understanding.analyze(demand_text)
        steps["understanding"] = understanding.model_dump()

        # Step 3
        similar_projects = self.vector_store.find_similar(demand_text, top_k=3)
        reuse_score = similar_projects[0]["similarity"] if similar_projects else 0.0
        steps["reuse_analysis"] = {
            "similar_projects": similar_projects,
            "best_reuse_score": reuse_score,
        }

        # Step 4
        decision = self.decision.decide(understanding, reuse_score)
        steps["decision"] = decision.model_dump()

        # Step 5
        allocation = self.allocation.allocate(understanding, decision)
        steps["allocation"] = allocation.model_dump()

        # Step 6
        exec_state = self.execution.create_execution_plan(understanding, decision, allocation)
        exec_state = self.execution.simulate_progress(exec_state, days_elapsed=simulate_days)
        steps["execution"] = exec_state.model_dump()

        # Step 7
        rebalancing = self.monitoring.check_and_rebalance(exec_state, allocation)
        steps["rebalancing"] = rebalancing.model_dump() if rebalancing else None

        # Step 8
        final_explanation = self.explanation.generate_final_explanation(
            understanding, decision, allocation, exec_state, rebalancing
        )
        steps["explanation"] = final_explanation

        return steps
