# AI Demand-to-Delivery Operating System

An AI-driven decision-making system that replaces manual delivery management. It accepts raw demand input, uses AI to understand and classify it, automatically selects execution strategies (AI agents, human teams, hybrid, or reuse), allocates resources, tracks execution, and dynamically adapts when issues arise.

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│ Demand Ingestion│────▶│ AI Understanding │────▶│ Decision Engine │
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                                                          │
┌─────────────────┐     ┌──────────────────┐     ┌───────▼────────┐
│  Explanation    │◀────│   Monitoring &   │◀────│   Resource     │
│  Layer          │     │   Rebalancing    │     │   Allocation   │
└─────────────────┘     └──────────────────┘     └───────┬────────┘
                                                          │
                        ┌──────────────────┐              │
                        │    Execution     │◀─────────────┘
                        │    Simulator     │
                        └──────────────────┘
```

## Modules

| Module | Purpose |
|--------|---------|
| **Demand Ingestion** | Accepts raw text input, normalizes and creates demand records |
| **AI Understanding** | Extracts problem type, domain, complexity, urgency, skills using LLM/rules |
| **Decision Engine** | Determines execution mode (AI/Human/Hybrid/Reuse) with reasoning |
| **Resource Allocation** | Matches demand to optimal team from resource pool |
| **Execution Simulator** | Creates tasks and simulates project progress |
| **Monitoring & Rebalancing** | Detects delays/issues and auto-corrects |
| **Explanation Layer** | Generates human-readable reasoning for all decisions |
| **Vector Store** | Past project memory for reuse detection (ChromaDB) |

## Quick Start

### Prerequisites

- Python 3.11+
- (Optional) OpenAI API key for LLM-powered analysis

### Installation

```bash
pip install -r requirements.txt
```

### Configuration

```bash
cp .env.example .env
```

Set your LLM provider (pick one):

```bash
# Option 1: Groq (recommended - fast, free tier available at console.groq.com)
GROQ_API_KEY=gsk_your_key_here
GROQ_MODEL=llama-3.1-70b-versatile

# Option 2: OpenAI
OPENAI_API_KEY=sk-your_key_here
OPENAI_MODEL=gpt-4o-mini

# Option 3: No key (uses intelligent rule-based fallbacks)
```

Priority: Groq > OpenAI > Rule-based fallback

### Run Demo (CLI)

```bash
# Single demand
python run_demo.py

# Custom demand
python run_demo.py "Build a real-time fraud detection system for banking"

# All sample demands
python run_demo.py --all
```

### Run API Server

```bash
uvicorn ai_delivery_os.api.main:app --reload --port 8000
```

API docs available at: http://localhost:8000/docs

### Run React Frontend (recommended)

```bash
# Terminal 1: Start backend
uvicorn ai_delivery_os.api.main:app --port 8000

# Terminal 2: Start frontend
cd frontend
npm install
npm run dev
```

Open http://localhost:3000 — the Vite dev server proxies API calls to the backend.

### Run Streamlit Frontend (alternative)

```bash
streamlit run ai_delivery_os/frontend/app.py
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/config` | GET | Active LLM provider info |
| `/api/pipeline/run` | POST | Run full pipeline |
| `/api/pipeline/steps` | POST | Run pipeline with step-by-step output |
| `/api/understand` | POST | Only analyze demand |
| `/api/decide` | POST | Analyze + decide execution |
| `/api/similar` | POST | Find similar past projects |
| `/api/sample-demands` | GET | Get sample demand texts |

## Key Differentiators

- **Multi-agent reasoning**: Combines rule-based logic with LLM reasoning
- **Decision-making logic**: Not just classification - full execution strategy with cost/time estimates
- **Rebalancing system**: Auto-detects delays and reassigns resources
- **Explanation engine**: Every decision includes human-readable reasoning
- **Reuse detection**: Vector similarity search against past project memory

## Tech Stack

- **Backend**: Python + FastAPI
- **AI**: Groq API (Llama 3.1 70B) or OpenAI API, with rule-based fallback
- **Vector Store**: ChromaDB (with keyword fallback)
- **Frontend**: React + Vite (dark theme, step-by-step visualization)
- **Alt Frontend**: Streamlit
- **Models**: Pydantic v2

## Project Structure

```
ai_delivery_os/
├── __init__.py
├── config.py                 # Configuration management
├── engines/
│   ├── ingestion.py          # Demand ingestion
│   ├── understanding.py      # AI understanding engine
│   ├── decision.py           # Decision engine (critical)
│   ├── allocation.py         # Resource allocation
│   ├── execution.py          # Execution simulator
│   ├── monitoring.py         # Monitoring & rebalancing
│   ├── explanation.py        # Explanation layer
│   ├── vector_store.py       # Past project memory
│   └── pipeline.py           # Main orchestrator
├── api/
│   └── main.py               # FastAPI endpoints
├── frontend/
│   └── app.py                # Streamlit UI
frontend/                         # React UI (Vite)
├── src/
│   ├── App.jsx               # Main app
│   ├── components/           # UI components
│   │   ├── Header.jsx
│   │   ├── DemandInput.jsx
│   │   ├── PipelineResults.jsx
│   │   └── steps/            # Step visualizations
│   └── index.css             # Global styles (dark theme)
├── models/
│   └── schemas.py            # Pydantic data models
└── db/
    └── __init__.py
run_demo.py                   # CLI demo script
requirements.txt              # Dependencies
```
