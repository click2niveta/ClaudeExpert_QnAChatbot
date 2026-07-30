"""Core retrieval-augmented generation: embed query, retrieve top chunks, ask Claude."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from anthropic import Anthropic
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

STORE_DIR = ROOT / "vector_store"
CLAUDE_MODEL = "claude-sonnet-5"

SYSTEM_PROMPT = """You are a support assistant that answers questions strictly using the provided \
documentation excerpts. Follow these rules:

1. Answer only from the excerpts given in the <context> block. Do not use outside knowledge.
2. If the excerpts don't contain the answer, say so plainly instead of guessing.
3. Cite the source document for each claim, e.g. (source: claude_rate_limits.md).
4. Be concise and direct."""


@dataclass
class RetrievedChunk:
    text: str
    source: str
    heading: str
    score: float


class RagIndex:
    def __init__(self) -> None:
        if not (STORE_DIR / "embeddings.npy").exists():
            raise FileNotFoundError(
                f"No index found in {STORE_DIR}. Run `python src/ingest.py` first."
            )
        self.embeddings = np.load(STORE_DIR / "embeddings.npy")
        self.metadata = json.loads((STORE_DIR / "metadata.json").read_text(encoding="utf-8"))
        model_name = (STORE_DIR / "model.txt").read_text(encoding="utf-8").strip()
        self.embedder = SentenceTransformer(model_name)

    def retrieve(self, query: str, top_k: int = 4) -> list[RetrievedChunk]:
        query_vec = self.embedder.encode([query], normalize_embeddings=True)[0]
        scores = self.embeddings @ query_vec
        top_indices = np.argsort(-scores)[:top_k]
        return [
            RetrievedChunk(
                text=self.metadata[i]["text"],
                source=self.metadata[i]["source"],
                heading=self.metadata[i]["heading"],
                score=float(scores[i]),
            )
            for i in top_indices
        ]


def build_context_block(chunks: list[RetrievedChunk]) -> str:
    parts = []
    for c in chunks:
        parts.append(f"[source: {c.source} | section: {c.heading or 'intro'}]\n{c.text}")
    return "\n\n---\n\n".join(parts)


def answer_question(index: RagIndex, client: Anthropic, question: str, top_k: int = 4) -> tuple[str, list[RetrievedChunk]]:
    chunks = index.retrieve(question, top_k=top_k)
    context = build_context_block(chunks)

    user_message = f"<context>\n{context}\n</context>\n\nQuestion: {question}"

    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )
    answer = "".join(block.text for block in response.content if block.type == "text")
    return answer, chunks


def get_client() -> Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key or api_key == "your-api-key-here":
        raise RuntimeError(
            "No Anthropic API key configured. Open .env in this project and replace "
            "'your-api-key-here' with your real key from https://console.anthropic.com/settings/keys"
        )
    return Anthropic(api_key=api_key)
