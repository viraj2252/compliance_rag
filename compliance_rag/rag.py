# rag.py (drop-in replacement for answer)
import os, asyncio
from typing import List
from dotenv import load_dotenv
from openai import OpenAI
from .search import hybrid_search

load_dotenv()

def build_prompt(question: str, rows: List[dict]) -> str:
    # rows are dict records with title/content/frameworks/control_id/source_url
    blocks = []
    for r in rows:
        frameworks = ", ".join(r.get("frameworks", []))
        blocks.append(
            f"- id: {r.get('control_id')}\n"
            f"  title: {r.get('title')}\n"
            f"  frameworks: {frameworks}\n"
            f"  source: {r.get('source_url')}\n"
            f"  content: |\n    {r.get('content')}"
        )
    context = "\n".join(blocks)

    return f"""You are a precise, standards-aware compliance assistant.
Use ONLY the context below. If the answer is not present, say you don't know.

Question: {question}

Context (YAML-like list of evidence records):
{context}

Instructions:
- Write a concise answer.
- For each bullet, include [id: CONTROL_ID | frameworks: ...] at the end.
- If applicable, include the source URL on its own line 'Source: <url>' for the primary evidence item used.
"""

def _post_filter(items, framework_filter):
    if not framework_filter:
        return items
    return [i for i in items if all(f in i.record["frameworks"] for f in framework_filter)]

async def answer(question: str, framework_filter: list[str] | None = None) -> str:
    items = await hybrid_search(question, top=20)
    items = _post_filter(items, framework_filter)
    if not items:
        # fall back to a broader pull if the filter left you with nothing
        items = await hybrid_search(question, top=10)

    # keep both content and metadata for citations
    rows = [i.record for i in items]
    prompt = build_prompt(question, rows)

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    model = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini")
    resp = client.chat.completions.create(
        model=model,
        temperature=0.2,
        max_tokens=700,
        messages=[
            {"role": "system", "content": "You ground all claims in provided evidence; you never invent framework names."},
            {"role": "user", "content": prompt},
        ],
    )
    return resp.choices[0].message.content
