# schema.py
import os
from semantic_kernel.connectors.ai.open_ai import OpenAITextEmbedding
from semantic_kernel.data.vector import VectorStoreCollectionDefinition, VectorStoreField

EMBED_DIM = 1536  # text-embedding-3-small

def compliance_definition() -> VectorStoreCollectionDefinition:
    """
    A model-free schema definition for our 'compliance-evidence' collection.
    We'll store plain Python dicts as records.
    """
    return VectorStoreCollectionDefinition(
        collection_name="compliance-evidence",
        fields=[
            # key
            VectorStoreField("key",   name="id",            type="str"),

            # data (filterable &/or full-text)
            VectorStoreField("data",  name="control_id",    type="str",         is_indexed=True),
            VectorStoreField("data",  name="title",         type="str",         is_full_text_indexed=True),
            VectorStoreField("data",  name="content",       type="str",         is_full_text_indexed=True),
            VectorStoreField("data",  name="frameworks",    type="list[str]",   is_indexed=True),
            VectorStoreField("data",  name="categories",    type="list[str]",   is_indexed=True),
            VectorStoreField("data",  name="evidence_type", type="str",         is_indexed=True),
            VectorStoreField("data",  name="source_url",    type="str"),

            # vector — let SK create embeddings automatically from the provided string
            VectorStoreField(
                "vector",
                name="embedding",
                type="float",
                dimensions=EMBED_DIM,
                # Auto-embedding: if you upsert a STRING in 'embedding', SK will embed that string
                embedding_generator=OpenAITextEmbedding(
                    api_key=os.getenv("OPENAI_API_KEY"),
                    ai_model_id=os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small"),
                ),
            ),
        ],
    )
