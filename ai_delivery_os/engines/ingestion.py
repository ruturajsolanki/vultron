"""Demand Ingestion Engine - Entry point for raw demand text"""
import uuid
from datetime import datetime

from ai_delivery_os.models.schemas import DemandInput


class DemandIngestionEngine:
    """Accepts raw demand text, normalizes it, and prepares it for the pipeline."""

    def ingest(self, raw_text: str, source: str = "manual") -> dict:
        """Ingest raw demand text and produce a normalized demand record."""
        demand_id = f"DEM-{uuid.uuid4().hex[:8].upper()}"
        demand = DemandInput(text=raw_text.strip(), source=source)

        return {
            "demand_id": demand_id,
            "text": demand.text,
            "source": demand.source,
            "ingested_at": datetime.utcnow().isoformat(),
            "char_count": len(demand.text),
            "word_count": len(demand.text.split()),
        }
