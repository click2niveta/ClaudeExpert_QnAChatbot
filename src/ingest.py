"""Builds the vector store from markdown documents in data/.

Usage: python src/ingest.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

from chunking import chunk_document

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
STORE_DIR = ROOT / "vector_store"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"


def main() -> None:
    doc_paths = sorted(DATA_DIR.glob("*.md"))
    if not doc_paths:
        raise SystemExit(f"No markdown files found in {DATA_DIR}")

    all_chunks = []
    for path in doc_paths:
        text = path.read_text(encoding="utf-8")
        all_chunks.extend(chunk_document(text, source=path.name))

    print(f"Loaded {len(doc_paths)} documents, split into {len(all_chunks)} chunks.")

    model = SentenceTransformer(EMBEDDING_MODEL)
    texts = [c.text for c in all_chunks]
    embeddings = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)

    STORE_DIR.mkdir(exist_ok=True)
    np.save(STORE_DIR / "embeddings.npy", embeddings.astype(np.float32))

    metadata = [
        {"text": c.text, "source": c.source, "heading": c.heading, "chunk_id": c.chunk_id}
        for c in all_chunks
    ]
    (STORE_DIR / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    (STORE_DIR / "model.txt").write_text(EMBEDDING_MODEL, encoding="utf-8")

    print(f"Saved index to {STORE_DIR} ({embeddings.shape[0]} vectors, dim={embeddings.shape[1]})")


if __name__ == "__main__":
    main()
