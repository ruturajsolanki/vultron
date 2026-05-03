"""Vector Store - Past project memory for reuse detection via similarity search"""
import hashlib
from typing import Optional

try:
    import chromadb
    from chromadb.config import Settings
    HAS_CHROMA = True
except ImportError:
    HAS_CHROMA = False

from ai_delivery_os.config import CHROMA_PERSIST_DIR


# Seed data: past projects for similarity matching
PAST_PROJECTS = [
    {
        "id": "proj_001",
        "description": "Banking chatbot with FAQ handling and account balance queries",
        "domain": "banking",
        "problem_type": "chatbot",
        "complexity": "medium",
        "outcome": "successful",
        "reuse_components": ["dialog_manager", "intent_classifier", "banking_knowledge_base"],
    },
    {
        "id": "proj_002",
        "description": "Fraud detection ML model for credit card transactions using ensemble methods",
        "domain": "banking",
        "problem_type": "ml_model",
        "complexity": "high",
        "outcome": "successful",
        "reuse_components": ["feature_pipeline", "model_training_framework", "alert_system"],
    },
    {
        "id": "proj_003",
        "description": "HR chatbot for employee onboarding and policy questions",
        "domain": "hr",
        "problem_type": "chatbot",
        "complexity": "low",
        "outcome": "successful",
        "reuse_components": ["dialog_manager", "hr_knowledge_base", "slack_integration"],
    },
    {
        "id": "proj_004",
        "description": "Invoice processing automation with OCR and data extraction",
        "domain": "finance",
        "problem_type": "automation",
        "complexity": "medium",
        "outcome": "successful",
        "reuse_components": ["ocr_pipeline", "data_extraction", "validation_rules", "erp_connector"],
    },
    {
        "id": "proj_005",
        "description": "Customer support chatbot with multilingual NLP and sentiment analysis",
        "domain": "retail",
        "problem_type": "chatbot",
        "complexity": "high",
        "outcome": "successful",
        "reuse_components": ["multilingual_nlp", "sentiment_engine", "escalation_logic"],
    },
    {
        "id": "proj_006",
        "description": "Real-time analytics dashboard for sales performance tracking",
        "domain": "retail",
        "problem_type": "analytics",
        "complexity": "medium",
        "outcome": "successful",
        "reuse_components": ["data_pipeline", "visualization_framework", "alert_system"],
    },
    {
        "id": "proj_007",
        "description": "Insurance claim processing automation with document classification",
        "domain": "insurance",
        "problem_type": "automation",
        "complexity": "high",
        "outcome": "successful",
        "reuse_components": ["document_classifier", "extraction_pipeline", "workflow_engine"],
    },
]


class VectorStoreEngine:
    """
    Maintains a vector store of past projects for similarity-based reuse detection.
    Falls back to keyword matching if ChromaDB is unavailable.
    """

    def __init__(self):
        self._collection = None
        self._initialized = False

    def initialize(self):
        """Initialize the vector store with past project data."""
        if self._initialized:
            return

        if HAS_CHROMA:
            try:
                client = chromadb.Client(Settings(anonymized_telemetry=False))
                self._collection = client.get_or_create_collection(
                    name="past_projects",
                    metadata={"hnsw:space": "cosine"},
                )
                # Add seed data
                self._collection.upsert(
                    ids=[p["id"] for p in PAST_PROJECTS],
                    documents=[p["description"] for p in PAST_PROJECTS],
                    metadatas=[{
                        "domain": p["domain"],
                        "problem_type": p["problem_type"],
                        "complexity": p["complexity"],
                    } for p in PAST_PROJECTS],
                )
                self._initialized = True
            except Exception:
                self._initialized = True
        else:
            self._initialized = True

    def find_similar(self, demand_text: str, top_k: int = 3) -> list[dict]:
        """Find similar past projects. Returns list of matches with scores."""
        self.initialize()

        if self._collection is not None:
            return self._chroma_search(demand_text, top_k)
        return self._keyword_search(demand_text, top_k)

    def get_reuse_score(self, demand_text: str) -> float:
        """Get a single reuse score (0-1) for the demand against past projects."""
        matches = self.find_similar(demand_text, top_k=1)
        if not matches:
            return 0.0
        return matches[0]["similarity"]

    def _chroma_search(self, demand_text: str, top_k: int) -> list[dict]:
        """Search using ChromaDB vector similarity."""
        results = self._collection.query(
            query_texts=[demand_text],
            n_results=top_k,
        )

        matches = []
        if results and results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                distance = results["distances"][0][i] if results["distances"] else 1.0
                similarity = max(0.0, 1.0 - distance)
                metadata = results["metadatas"][0][i] if results["metadatas"] else {}

                project = next(
                    (p for p in PAST_PROJECTS if p["id"] == results["ids"][0][i]), {}
                )

                matches.append({
                    "project_id": results["ids"][0][i],
                    "description": doc,
                    "similarity": round(similarity, 3),
                    "domain": metadata.get("domain", "unknown"),
                    "problem_type": metadata.get("problem_type", "unknown"),
                    "reuse_components": project.get("reuse_components", []),
                })

        return matches

    def _keyword_search(self, demand_text: str, top_k: int) -> list[dict]:
        """Fallback keyword-based similarity when ChromaDB is unavailable."""
        demand_words = set(demand_text.lower().split())
        scored = []

        for project in PAST_PROJECTS:
            proj_words = set(project["description"].lower().split())
            # Jaccard similarity
            intersection = demand_words & proj_words
            union = demand_words | proj_words
            similarity = len(intersection) / max(len(union), 1)

            # Boost for matching domain/problem type keywords
            if project["domain"] in demand_text.lower():
                similarity += 0.15
            if project["problem_type"] in demand_text.lower():
                similarity += 0.15

            similarity = min(1.0, similarity)
            scored.append({
                "project_id": project["id"],
                "description": project["description"],
                "similarity": round(similarity, 3),
                "domain": project["domain"],
                "problem_type": project["problem_type"],
                "reuse_components": project["reuse_components"],
            })

        scored.sort(key=lambda x: x["similarity"], reverse=True)
        return scored[:top_k]
