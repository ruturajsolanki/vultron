"""FastAPI backend for the AI Demand-to-Delivery OS"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ai_delivery_os.engines.pipeline import DeliveryPipeline
from ai_delivery_os.engines.vector_store import VectorStoreEngine
from ai_delivery_os.config import LLM_PROVIDER, get_model_name

app = FastAPI(
    title="AI Demand-to-Delivery OS",
    description="AI-driven decision-making system that replaces manual delivery management",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline = DeliveryPipeline()


class DemandRequest(BaseModel):
    text: str
    simulate_days: int = 5


class SimilarityRequest(BaseModel):
    text: str
    top_k: int = 3


@app.get("/health")
def health_check():
    return {"status": "healthy", "system": "AI Demand-to-Delivery OS"}


@app.get("/api/config")
def get_config():
    """Return current LLM provider configuration."""
    return {
        "llm_provider": LLM_PROVIDER,
        "model": get_model_name() if LLM_PROVIDER != "mock" else "rule-based (no API key)",
        "ai_enabled": LLM_PROVIDER != "mock",
    }


@app.post("/api/pipeline/run")
def run_pipeline(request: DemandRequest):
    """Run the full pipeline end-to-end."""
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Demand text cannot be empty")
    try:
        result = pipeline.run(request.text, simulate_days=request.simulate_days)
        return result.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/pipeline/steps")
def run_pipeline_steps(request: DemandRequest):
    """Run the pipeline returning each step's output."""
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Demand text cannot be empty")
    try:
        return pipeline.run_step_by_step(request.text, simulate_days=request.simulate_days)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/understand")
def understand_demand(request: DemandRequest):
    """Only run the understanding engine."""
    try:
        result = pipeline.understanding.analyze(request.text)
        return result.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/decide")
def decide_execution(request: DemandRequest):
    """Run understanding + decision engines."""
    try:
        understanding = pipeline.understanding.analyze(request.text)
        reuse_score = pipeline.vector_store.get_reuse_score(request.text)
        decision = pipeline.decision.decide(understanding, reuse_score)
        return {
            "understanding": understanding.model_dump(),
            "reuse_score": reuse_score,
            "decision": decision.model_dump(),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/similar")
def find_similar_projects(request: SimilarityRequest):
    """Search for similar past projects."""
    try:
        results = pipeline.vector_store.find_similar(request.text, top_k=request.top_k)
        return {"matches": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/sample-demands")
def get_sample_demands():
    """Return sample demand texts for testing."""
    return {
        "samples": [
            "Build fraud detection AI for banking",
            "Create internal HR chatbot",
            "Automate invoice processing using AI",
            "Customer support chatbot with multilingual support",
            "Real-time analytics dashboard for e-commerce sales",
            "Insurance claim processing automation with document classification",
        ]
    }
