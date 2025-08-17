import asyncio, os, uuid, yaml
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
from semantic_kernel.connectors.qdrant import QdrantCollection
from .schema import compliance_definition

load_dotenv()

def _ensure_uuid(val: Optional[str]) -> str:
    """Return val if it's a valid UUID string; otherwise return a new uuid4 string."""
    if val:
        try:
            return str(uuid.UUID(val))
        except Exception:
            pass
    return str(uuid.uuid4())

def load_yaml(path: str) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or []

    records: List[Dict[str, Any]] = []
    for r in raw:
        # prefer explicit control_id; fall back to legacy 'id' if present
        control_id = r.get("control_id") or r.get("id") or ""
        # Qdrant point ID must be UUID or uint
        rid = _ensure_uuid(r.get("id"))

        records.append({
            "id": rid,                                 # Qdrant point id (UUID)
            "control_id": control_id,                  # human-friendly id like AC-001
            "title": r.get("title",""),
            "content": r.get("content",""),
            "frameworks": r.get("frameworks",[]),
            "categories": r.get("categories",[]),
            "evidence_type": r.get("evidence_type","manual"),
            "source_url": r.get("source_url"),
            "updated_at": r.get("updated_at"),
            "automated_score": int(r.get("automated_score", 0)),

            # Seed auto-embedding with compact text; SK will embed this string
            "embedding": " ".join([
                r.get("title",""),
                control_id,
                *r.get("categories",[]),
                *r.get("frameworks",[]),
            ]),
        })
    return records

async def ingest_yaml(path: str):
    definition = compliance_definition()
    async with QdrantCollection[str, dict](record_type=dict, definition=definition) as col:
        if os.getenv("RESET_INDEX") == "1":
            await col.qdrant_client.delete_collection(collection_name=definition.collection_name)
        try:
            await col.ensure_collection_exists()
        except Exception as e:
            if "already exists" not in str(e).lower():
                raise
        await col.upsert(load_yaml(path))

if __name__ == "__main__":
    asyncio.run(ingest_yaml("data/controls.yaml"))
