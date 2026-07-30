# Claude Docs Q&A — RAG Chatbot

A retrieval-augmented generation (RAG) chatbot that answers questions using a local knowledge base
of Claude/Anthropic documentation (`data/*.md`), instead of relying on the model's own training data.

## Architecture

1. **Ingest** (`src/ingest.py`) — splits each markdown doc into heading-bounded, word-overlapped
   chunks (`src/chunking.py`), embeds them locally with `sentence-transformers`
   (`all-MiniLM-L6-v2` — no API key or network call needed for this step), and saves the vectors +
   metadata to `vector_store/`.
2. **Retrieve** (`src/rag.py`) — embeds the user's question with the same model, ranks all stored
   chunks by cosine similarity, and takes the top 4.
3. **Generate** (`src/rag.py`) — sends the retrieved chunks as `<context>` plus the question to
   Claude (`claude-sonnet-5`), with a system prompt that restricts answers to the provided context
   and requires source citations.

```
data/*.md → chunking.py → ingest.py → vector_store/ (embeddings.npy, metadata.json)
                                              │
                                     user question ──► rag.py: embed → cosine similarity search
                                              │                              │
                                              └──────────► top-k chunks ─────┘
                                                                 │
                                                     Claude API (claude-sonnet-5)
                                                                 │
                                                          grounded answer
```

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python src/ingest.py       # builds vector_store/ — rerun after editing data/*.md
```

Then open `.env` in this folder and replace `your-api-key-here` with your real key from
[console.anthropic.com/settings/keys](https://console.anthropic.com/settings/keys).
`.env` is gitignored, so the key never gets committed.

## Run

CLI:
```bash
python chat.py
```

Web UI:
```bash
streamlit run app.py
```

## Project layout

- `data/` — source documents (Claude models, tool use, rate limits, context windows/thinking)
- `src/chunking.py` — markdown chunking (heading-aware, with word overlap)
- `src/ingest.py` — builds `vector_store/` (embeddings.npy, metadata.json)
- `src/rag.py` — retrieval (cosine similarity) + Claude generation core
- `chat.py` — terminal chat loop
- `app.py` — Streamlit chat UI, shows retrieved sources per answer
- `vector_store/` — generated index (safe to delete and rebuild with `ingest.py`)

## Notes

- Swap in your own documents by replacing the files in `data/` and rerunning `python src/ingest.py`.
- Retrieval (embedding + similarity search) runs fully locally and was verified independently of
  the Claude API. The generation step requires a valid `ANTHROPIC_API_KEY` in `.env`.
