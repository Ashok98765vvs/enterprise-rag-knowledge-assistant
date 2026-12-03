# Architecture

## Components
- **FastAPI**: HTTP API, JWT login, role checks.
- **Ingest**: parses PDF/DOCX/TXT/MD, splits into chunks, creates embeddings.
- **Chroma**: vector store holding chunks and metadata (file, page, allowed roles).
- **Retriever**: semantic search with a role-based metadata filter.
- **LLM**: generates an answer using only the retrieved chunks.
- **Observability**: Prometheus-style /metrics and JSON logs.
- **Evaluation**: hit-rate, MRR and groundedness via `python -m app.evaluation.run_eval`.

## Request flow
1. Client requests a token at `/auth/token`.
2. Documents are uploaded at `/ingest`, then chunked, embedded and stored with role metadata.
3. `/query` embeds the question and retrieves top-k chunks the user's role may see.
4. The LLM answers from those chunks and the API returns the answer plus citations.

## Design decisions
- Role filtering happens at retrieval time, so restricted content never reaches the LLM.
- Offline demo mode works without an API key.
