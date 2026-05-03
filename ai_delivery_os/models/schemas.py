"""Pydantic schemas for structured data flowing through the system"""
from __future__ import annotations

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class ProblemType(str, Enum):
    CHATBOT = "chatbot"
    ANALYTICS = "analytics"
    AUTOMATION = "automation"
    ML_MODEL = "ml_model"
    DATA_PIPELINE = "data_pipeline"
    INTEGRATION = "integration"
    OTHER = "other"


class Domain(str, Enum):
    BANKING = "banking"
    HEALTHCARE = "healthcare"
    RETAIL = "retail"
    INSURANCE = "insurance"
    TELECOM = "telecom"
    HR = "hr"
    FINANCE = "finance"
    GENERAL = "general"


class Complexity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Urgency(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ExecutionMode(str, Enum):
    AI_AGENT = "ai_agent"
    HUMAN_TEAM = "human_team"
    HYBRID = "hybrid"
    REUSE_EXISTING = "reuse_existing"


class ProjectType(str, Enum):
    PROJECT = "project"
    POC = "poc"
    HACKATHON = "hackathon"
    PARTNER = "partner"


class ResourceType(str, Enum):
    BACKEND_ENGINEER = "backend_engineer"
    FRONTEND_ENGINEER = "frontend_engineer"
    AI_ENGINEER = "ai_engineer"
    DATA_ENGINEER = "data_engineer"
    CODE_GENERATOR_AGENT = "code_generator_agent"
    CHATBOT_BUILDER_AGENT = "chatbot_builder_agent"
    DATA_ANALYST_AGENT = "data_analyst_agent"
    AUTOMATION_AGENT = "automation_agent"
    PARTNER_VENDOR = "partner_vendor"


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    DELAYED = "delayed"
    REASSIGNED = "reassigned"


# --- Input ---

class DemandInput(BaseModel):
    text: str = Field(..., description="Raw demand text (email, ticket, etc.)")
    source: str = Field(default="manual", description="Source of demand")
    priority_override: Optional[Urgency] = None


# --- AI Understanding Output ---

class DemandUnderstanding(BaseModel):
    problem_type: ProblemType
    domain: Domain
    complexity: Complexity
    urgency: Urgency
    required_skills: list[str]
    key_features: list[str]
    estimated_scope_days: int
    summary: str


# --- Decision Output ---

class ExecutionDecision(BaseModel):
    execution_mode: ExecutionMode
    project_type: ProjectType
    reasoning: str
    estimated_cost_usd: float
    estimated_time_days: int
    confidence_score: float = Field(ge=0.0, le=1.0)
    risk_factors: list[str]
    reuse_percentage: float = Field(default=0.0, ge=0.0, le=1.0)


# --- Resource Allocation ---

class AllocatedResource(BaseModel):
    resource_type: ResourceType
    name: str
    allocation_percentage: float = Field(ge=0.0, le=1.0)
    skills: list[str]
    cost_per_day: float


class ResourceAllocation(BaseModel):
    team: list[AllocatedResource]
    total_daily_cost: float
    allocation_reasoning: str


# --- Execution Task ---

class ExecutionTask(BaseModel):
    task_id: str
    name: str
    assigned_to: str
    status: TaskStatus
    progress_pct: float = Field(ge=0.0, le=100.0)
    estimated_hours: float
    actual_hours: float = 0.0


class ExecutionState(BaseModel):
    tasks: list[ExecutionTask]
    overall_progress_pct: float
    elapsed_days: int
    is_delayed: bool = False
    delay_reason: Optional[str] = None


# --- Rebalancing ---

class RebalancingAction(BaseModel):
    action_type: str
    target_task: str
    old_resource: Optional[str] = None
    new_resource: Optional[str] = None
    reasoning: str


class RebalancingEvent(BaseModel):
    trigger: str
    actions: list[RebalancingAction]
    explanation: str


# --- Full Pipeline Result ---

class PipelineResult(BaseModel):
    demand_id: str
    original_input: str
    understanding: DemandUnderstanding
    decision: ExecutionDecision
    allocation: ResourceAllocation
    execution: ExecutionState
    rebalancing: Optional[RebalancingEvent] = None
    final_explanation: str
