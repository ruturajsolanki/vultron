"""Configuration for the AI Delivery OS"""
import os
from dotenv import load_dotenv

load_dotenv()

# LLM Provider configuration (Groq takes priority if both are set)
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./delivery_os.db")
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")

# Provider selection: Groq > OpenAI > Mock
LLM_PROVIDER = "groq" if GROQ_API_KEY else ("openai" if OPENAI_API_KEY else "mock")
USE_MOCK_LLM = LLM_PROVIDER == "mock"


def get_llm_client():
    """Create an OpenAI-compatible client for the configured LLM provider."""
    from openai import OpenAI

    if LLM_PROVIDER == "groq":
        return OpenAI(api_key=GROQ_API_KEY, base_url=GROQ_BASE_URL)
    elif LLM_PROVIDER == "openai":
        return OpenAI(api_key=OPENAI_API_KEY)
    return None


def get_model_name() -> str:
    """Return the model name for the active provider."""
    if LLM_PROVIDER == "groq":
        return GROQ_MODEL
    return OPENAI_MODEL
