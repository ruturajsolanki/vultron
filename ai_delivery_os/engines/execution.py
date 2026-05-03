"""Execution Simulator - Simulates task progress with realistic delays"""
import uuid
import random
from typing import Optional

from ai_delivery_os.models.schemas import (
    DemandUnderstanding,
    ExecutionDecision,
    ResourceAllocation,
    ExecutionState,
    ExecutionTask,
    TaskStatus,
    ExecutionMode,
    Complexity,
)


# Task templates by problem type
TASK_TEMPLATES = {
    "chatbot": [
        "Design conversation flows",
        "Build NLP intent classifier",
        "Implement dialog management",
        "Create knowledge base",
        "Build response generation",
        "Integration testing",
        "Deploy and monitor",
    ],
    "ml_model": [
        "Data collection and preprocessing",
        "Feature engineering",
        "Model architecture design",
        "Model training and tuning",
        "Evaluation and validation",
        "API wrapper development",
        "Deployment pipeline",
    ],
    "automation": [
        "Process mapping and analysis",
        "Workflow design",
        "Rule engine implementation",
        "Integration connectors",
        "Error handling logic",
        "End-to-end testing",
        "Deployment and monitoring",
    ],
    "analytics": [
        "Data source identification",
        "ETL pipeline setup",
        "Data modeling",
        "Dashboard design",
        "Visualization implementation",
        "Alert configuration",
        "User acceptance testing",
    ],
    "default": [
        "Requirements analysis",
        "Architecture design",
        "Core implementation",
        "Integration development",
        "Testing and QA",
        "Documentation",
        "Deployment",
    ],
}


class ExecutionSimulator:
    """
    Simulates project execution with realistic task progress, 
    including potential delays and blockers.
    """

    def create_execution_plan(
        self,
        understanding: DemandUnderstanding,
        decision: ExecutionDecision,
        allocation: ResourceAllocation,
    ) -> ExecutionState:
        """Generate a realistic execution plan with tasks."""
        templates = TASK_TEMPLATES.get(
            understanding.problem_type.value, TASK_TEMPLATES["default"]
        )

        team_names = [r.name for r in allocation.team]
        tasks = []

        for i, task_name in enumerate(templates):
            assigned = team_names[i % len(team_names)] if team_names else "Unassigned"
            hours = self._estimate_task_hours(understanding, decision, i, len(templates))

            tasks.append(ExecutionTask(
                task_id=f"TASK-{uuid.uuid4().hex[:6].upper()}",
                name=task_name,
                assigned_to=assigned,
                status=TaskStatus.PENDING,
                progress_pct=0.0,
                estimated_hours=hours,
            ))

        return ExecutionState(
            tasks=tasks,
            overall_progress_pct=0.0,
            elapsed_days=0,
        )

    def simulate_progress(
        self, state: ExecutionState, days_elapsed: int = 5
    ) -> ExecutionState:
        """
        Simulate progress over time. Introduces realistic patterns:
        - Early tasks complete first
        - Some tasks may get delayed
        - Progress is not perfectly linear
        """
        total_tasks = len(state.tasks)
        tasks_to_progress = max(1, int(total_tasks * 0.6))

        for i, task in enumerate(state.tasks):
            if i < tasks_to_progress:
                # Simulate varying progress
                if i < total_tasks // 3:
                    task.status = TaskStatus.COMPLETED
                    task.progress_pct = 100.0
                    task.actual_hours = task.estimated_hours * random.uniform(0.8, 1.1)
                elif i < total_tasks * 2 // 3:
                    task.status = TaskStatus.IN_PROGRESS
                    task.progress_pct = random.uniform(40.0, 80.0)
                    task.actual_hours = task.estimated_hours * (task.progress_pct / 100)
                else:
                    task.status = TaskStatus.IN_PROGRESS
                    task.progress_pct = random.uniform(10.0, 30.0)
                    task.actual_hours = task.estimated_hours * (task.progress_pct / 100)

        # Introduce a delay on one task
        delay_idx = total_tasks // 2
        if delay_idx < len(state.tasks):
            state.tasks[delay_idx].status = TaskStatus.DELAYED
            state.tasks[delay_idx].progress_pct = min(state.tasks[delay_idx].progress_pct, 25.0)
            state.is_delayed = True
            state.delay_reason = f"Task '{state.tasks[delay_idx].name}' blocked due to dependency issue"

        overall = sum(t.progress_pct for t in state.tasks) / total_tasks
        state.overall_progress_pct = round(overall, 1)
        state.elapsed_days = days_elapsed

        return state

    def _estimate_task_hours(
        self,
        understanding: DemandUnderstanding,
        decision: ExecutionDecision,
        task_index: int,
        total_tasks: int,
    ) -> float:
        base_hours = decision.estimated_time_days * 8 / total_tasks

        # Complexity multiplier
        complexity_mult = {"low": 0.7, "medium": 1.0, "high": 1.4}
        mult = complexity_mult.get(understanding.complexity.value, 1.0)

        # AI execution is faster
        if decision.execution_mode == ExecutionMode.AI_AGENT:
            mult *= 0.5
        elif decision.execution_mode == ExecutionMode.REUSE_EXISTING:
            mult *= 0.4

        return round(base_hours * mult, 1)
