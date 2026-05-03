"""AI Understanding Engine - Extracts structured meaning from raw demand"""
import json
from typing import Optional

from ai_delivery_os.models.schemas import (
    DemandUnderstanding,
    ProblemType,
    Domain,
    Complexity,
    Urgency,
)
from ai_delivery_os.config import USE_MOCK_LLM, OPENAI_API_KEY, OPENAI_MODEL


UNDERSTANDING_PROMPT = """You are an AI system analyst. Given a raw demand/requirement text, extract structured information.

Analyze the following demand and return a JSON object with these fields:
- problem_type: one of [chatbot, analytics, automation, ml_model, data_pipeline, integration, other]
- domain: one of [banking, healthcare, retail, insurance, telecom, hr, finance, general]
- complexity: one of [low, medium, high]
- urgency: one of [low, medium, high]
- required_skills: list of technical skills needed
- key_features: list of main features to build
- estimated_scope_days: integer estimate of days to deliver
- summary: one-sentence summary of the demand

Demand text: "{demand_text}"

Return ONLY valid JSON, no markdown."""


class AIUnderstandingEngine:
    """Uses LLM to extract structured understanding from raw demand text."""

    def __init__(self):
        self._client = None

    def _get_client(self):
        if self._client is None and not USE_MOCK_LLM:
            from openai import OpenAI
            self._client = OpenAI(api_key=OPENAI_API_KEY)
        return self._client

    def analyze(self, demand_text: str) -> DemandUnderstanding:
        """Analyze demand text and return structured understanding."""
        if USE_MOCK_LLM:
            return self._mock_analyze(demand_text)
        return self._llm_analyze(demand_text)

    def _llm_analyze(self, demand_text: str) -> DemandUnderstanding:
        """Use OpenAI to analyze demand."""
        client = self._get_client()
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a precise AI system analyst. Return only valid JSON."},
                {"role": "user", "content": UNDERSTANDING_PROMPT.format(demand_text=demand_text)},
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        data = json.loads(response.choices[0].message.content)
        return DemandUnderstanding(**data)

    def _mock_analyze(self, demand_text: str) -> DemandUnderstanding:
        """Rule-based fallback when no LLM is available."""
        text_lower = demand_text.lower()

        problem_type = self._detect_problem_type(text_lower)
        domain = self._detect_domain(text_lower)
        complexity = self._detect_complexity(text_lower)
        urgency = self._detect_urgency(text_lower)
        skills = self._detect_skills(text_lower, problem_type)
        features = self._detect_features(text_lower)
        scope = self._estimate_scope(complexity)

        return DemandUnderstanding(
            problem_type=problem_type,
            domain=domain,
            complexity=complexity,
            urgency=urgency,
            required_skills=skills,
            key_features=features,
            estimated_scope_days=scope,
            summary=f"Build a {problem_type.value} solution for {domain.value} domain",
        )

    def _detect_problem_type(self, text: str) -> ProblemType:
        if any(w in text for w in ["chatbot", "chat bot", "conversational", "support bot"]):
            return ProblemType.CHATBOT
        if any(w in text for w in ["analytics", "dashboard", "reporting", "insights"]):
            return ProblemType.ANALYTICS
        if any(w in text for w in ["automat", "rpa", "workflow", "process"]):
            return ProblemType.AUTOMATION
        if any(w in text for w in ["fraud", "predict", "detection", "ml", "model", "classify"]):
            return ProblemType.ML_MODEL
        if any(w in text for w in ["pipeline", "etl", "data flow", "ingestion"]):
            return ProblemType.DATA_PIPELINE
        if any(w in text for w in ["integrat", "api", "connect"]):
            return ProblemType.INTEGRATION
        return ProblemType.OTHER

    def _detect_domain(self, text: str) -> Domain:
        if any(w in text for w in ["bank", "fintech", "payment", "transaction"]):
            return Domain.BANKING
        if any(w in text for w in ["health", "medical", "patient", "clinical"]):
            return Domain.HEALTHCARE
        if any(w in text for w in ["retail", "ecommerce", "shop", "store"]):
            return Domain.RETAIL
        if any(w in text for w in ["insurance", "claim", "policy"]):
            return Domain.INSURANCE
        if any(w in text for w in ["telecom", "network", "mobile"]):
            return Domain.TELECOM
        if any(w in text for w in ["hr", "human resource", "employee", "hiring"]):
            return Domain.HR
        if any(w in text for w in ["finance", "accounting", "invoice", "billing"]):
            return Domain.FINANCE
        return Domain.GENERAL

    def _detect_complexity(self, text: str) -> Complexity:
        high_indicators = ["fraud", "multilingual", "real-time", "scalab", "enterprise", "compliance"]
        medium_indicators = ["integrat", "custom", "multiple", "ai", "machine learning"]

        high_count = sum(1 for w in high_indicators if w in text)
        medium_count = sum(1 for w in medium_indicators if w in text)

        if high_count >= 2:
            return Complexity.HIGH
        if high_count >= 1 or medium_count >= 2:
            return Complexity.MEDIUM
        return Complexity.LOW

    def _detect_urgency(self, text: str) -> Urgency:
        if any(w in text for w in ["urgent", "asap", "immediately", "critical"]):
            return Urgency.HIGH
        if any(w in text for w in ["soon", "priority", "important"]):
            return Urgency.MEDIUM
        return Urgency.LOW

    def _detect_skills(self, text: str, problem_type: ProblemType) -> list[str]:
        skills = ["python"]
        if problem_type == ProblemType.CHATBOT:
            skills.extend(["nlp", "llm", "conversational_ai"])
        elif problem_type == ProblemType.ML_MODEL:
            skills.extend(["machine_learning", "data_science", "model_training"])
        elif problem_type == ProblemType.AUTOMATION:
            skills.extend(["workflow_automation", "rpa", "api_integration"])
        elif problem_type == ProblemType.ANALYTICS:
            skills.extend(["data_analytics", "visualization", "sql"])
        if "api" in text or "integrat" in text:
            skills.append("api_development")
        if "cloud" in text or "aws" in text or "azure" in text:
            skills.append("cloud_infrastructure")
        return list(set(skills))

    def _detect_features(self, text: str) -> list[str]:
        features = []
        feature_keywords = {
            "fraud detection": "fraud_detection",
            "multilingual": "multilingual_support",
            "real-time": "real_time_processing",
            "invoice": "invoice_processing",
            "chatbot": "conversational_interface",
            "analytics": "analytics_dashboard",
            "automat": "process_automation",
            "support": "customer_support",
        }
        for keyword, feature in feature_keywords.items():
            if keyword in text:
                features.append(feature)
        if not features:
            features.append("core_functionality")
        return features

    def _estimate_scope(self, complexity: Complexity) -> int:
        scope_map = {Complexity.LOW: 14, Complexity.MEDIUM: 30, Complexity.HIGH: 60}
        return scope_map[complexity]
