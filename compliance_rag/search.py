# search.py
import asyncio
from qdrant_client.http.exceptions import UnexpectedResponse   # <-- add this
from semantic_kernel.connectors.qdrant import QdrantCollection
from .schema import compliance_definition

async def _col() -> QdrantCollection[str, dict]:
    return QdrantCollection[str, dict](record_type=dict, definition=compliance_definition())

async def vector_search(query: str, top: int = 10):
    async with await _col() as col:
        try:
            await col.ensure_collection_exists()
        except UnexpectedResponse as e:
            if "already exists" not in str(e).lower():
                raise
        res = await col.search(
            query,
            vector_property_name="embedding",
            top=top,
            include_vectors=False,
        )
        return [r async for r in res.results]

async def hybrid_search(query: str, top: int = 10):
    async with await _col() as col:
        try:
            await col.ensure_collection_exists()
        except UnexpectedResponse as e:
            if "already exists" not in str(e).lower():
                raise
        res = await col.hybrid_search(
            query,
            vector_property_name="embedding",
            additional_property_name="content",
            top=top,
            include_vectors=False,
        )
        return [r async for r in res.results]
