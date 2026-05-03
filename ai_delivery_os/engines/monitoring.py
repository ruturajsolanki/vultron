"""Monitoring & Rebalancing Engine - Detects issues and auto-corrects"""
from ai_delivery_os.models.schemas import (
    ExecutionState,
    ResourceAllocation,
    RebalancingEvent,
    RebalancingAction,
    TaskStatus,
    AllocatedResource,
    ResourceType,
)


class MonitoringEngine:
    """
    Monitors execution state and triggers rebalancing when:
    - Tasks are delayed beyond threshold
    - Skill gaps are detected
    - Resource utilization is uneven
    """

    DELAY_THRESHOLD_PCT = 20.0  # If progress is 20% below expected, trigger

    def check_and_rebalance(
        self,
        execution: ExecutionState,
        allocation: ResourceAllocation,
    ) -> RebalancingEvent | None:
        """Analyze execution state and rebalance if needed."""
        issues = self._detect_issues(execution)

        if not issues:
            return None

        actions = self._generate_actions(issues, execution, allocation)
        explanation = self._generate_explanation(issues, actions)

        return RebalancingEvent(
            trigger=issues[0]["type"],
            actions=actions,
            explanation=explanation,
        )

    def _detect_issues(self, execution: ExecutionState) -> list[dict]:
        """Detect problems in current execution state."""
        issues = []

        # Check for delayed tasks
        delayed_tasks = [t for t in execution.tasks if t.status == TaskStatus.DELAYED]
        if delayed_tasks:
            for task in delayed_tasks:
                issues.append({
                    "type": "task_delay",
                    "task_id": task.task_id,
                    "task_name": task.name,
                    "assigned_to": task.assigned_to,
                    "progress": task.progress_pct,
                })

        # Check for bottlenecks (one person assigned too many in-progress tasks)
        assignee_load = {}
        for task in execution.tasks:
            if task.status in (TaskStatus.IN_PROGRESS, TaskStatus.DELAYED):
                assignee_load.setdefault(task.assigned_to, []).append(task)

        for assignee, tasks in assignee_load.items():
            if len(tasks) > 2:
                issues.append({
                    "type": "overload",
                    "assignee": assignee,
                    "task_count": len(tasks),
                })

        # Check overall progress vs expected
        if execution.elapsed_days > 0 and execution.overall_progress_pct < 30.0:
            issues.append({
                "type": "slow_progress",
                "expected_pct": 50.0,
                "actual_pct": execution.overall_progress_pct,
            })

        return issues

    def _generate_actions(
        self,
        issues: list[dict],
        execution: ExecutionState,
        allocation: ResourceAllocation,
    ) -> list[RebalancingAction]:
        """Generate corrective actions for detected issues."""
        actions = []

        for issue in issues:
            if issue["type"] == "task_delay":
                # Find an AI agent or available resource to help
                ai_agent = self._find_available_ai_agent(allocation)
                actions.append(RebalancingAction(
                    action_type="reassign_support",
                    target_task=issue["task_name"],
                    old_resource=issue["assigned_to"],
                    new_resource=ai_agent.name if ai_agent else "Additional AI Agent",
                    reasoning=f"Task '{issue['task_name']}' is delayed at {issue['progress']:.0f}%. "
                              f"Adding AI agent support to accelerate.",
                ))

            elif issue["type"] == "overload":
                actions.append(RebalancingAction(
                    action_type="load_balance",
                    target_task=f"Tasks assigned to {issue['assignee']}",
                    old_resource=issue["assignee"],
                    new_resource="Redistributed across team",
                    reasoning=f"{issue['assignee']} is overloaded with {issue['task_count']} concurrent tasks. "
                              f"Redistributing to maintain velocity.",
                ))

            elif issue["type"] == "slow_progress":
                actions.append(RebalancingAction(
                    action_type="add_resource",
                    target_task="Overall project",
                    new_resource="AutoFlow-v2 (Automation Agent)",
                    reasoning=f"Overall progress ({issue['actual_pct']:.0f}%) is below target ({issue['expected_pct']:.0f}%). "
                              f"Adding automation agent to parallelize work.",
                ))

        return actions

    def _find_available_ai_agent(self, allocation: ResourceAllocation) -> AllocatedResource | None:
        """Find an AI agent from the current allocation or suggest one."""
        for resource in allocation.team:
            if "agent" in resource.resource_type.value.lower():
                return resource
        # Suggest a new one
        return AllocatedResource(
            resource_type=ResourceType.AUTOMATION_AGENT,
            name="AutoFlow-v2",
            allocation_percentage=1.0,
            skills=["workflow_automation", "rpa"],
            cost_per_day=45,
        )

    def _generate_explanation(
        self, issues: list[dict], actions: list[RebalancingAction]
    ) -> str:
        """Generate human-readable explanation of rebalancing."""
        parts = [f"Detected {len(issues)} issue(s) during execution monitoring."]

        for issue in issues:
            if issue["type"] == "task_delay":
                parts.append(f"- Delay detected on '{issue['task_name']}' (assigned to {issue['assigned_to']})")
            elif issue["type"] == "overload":
                parts.append(f"- Resource overload: {issue['assignee']} handling {issue['task_count']} tasks")
            elif issue["type"] == "slow_progress":
                parts.append(f"- Overall progress below target: {issue['actual_pct']:.0f}% vs {issue['expected_pct']:.0f}% expected")

        parts.append(f"\nApplied {len(actions)} corrective action(s):")
        for action in actions:
            parts.append(f"- {action.action_type}: {action.reasoning}")

        return "\n".join(parts)
