# Enterprise RAG Knowledge Assistant

![Python](https://img.shields.io/badge/python-3.11-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-009688) ![Docker](https://img.shields.io/badge/docker-ready-2496ED)

> Ask questions about your company documents and get answers with citations (file, page, snippet) - with role-based access control.

Built with FastAPI + LangChain + Chroma.

## What is RAG? (in plain words)
RAG = Retrieval-Augmented Generation.
1. You upload documents.
2. When you ask a question, the app finds the most relevant parts.
3. It answers using only those parts and tells you where they came from.

## What it can do
- Upload PDF, DOCX, TXT, MD files
- Search by meaning (vector search)
- Show citations: file, page, snippet
- Login with roles: admin, analyst, viewer (users only see allowed docs)
- Measure answer quality (hit-rate, MRR, groundedness)
- Metrics at /metrics and JSON logs
- Docker + AWS/Azure deployment notes

## Architecture

```mermaid
flowchart LR
  C[Client] --> A[FastAPI + JWT auth]
  A --> I[Ingest: parse + chunk + embed]
  I --> V[(Chroma vector store)]
  A --> R[Retriever with role filter]
  V --> R
  R --> L[LLM]
  L --> O[Answer + citations]
  A --> M[/metrics + JSON logs/]
```

More detail: [docs/architecture.md](docs/architecture.md)

## Run it in 4 steps
1. python -m venv .venv && source .venv/bin/activate
2. pip install -r requirements.txt
3. cp .env.example .env   (add OPENAI_API_KEY, or leave empty for offline demo mode)
4. uvicorn app.main:app --reload

Then open http://localhost:8000/docs

## Try it
1. Get a token: POST /auth/token (username: admin, password: admin123)
2. Upload a file: POST /ingest
3. Ask: POST /query  {"question": "What is the refund policy?"}

## Test and evaluate
- pytest -q
- python -m app.evaluation.run_eval

## Results
Run the eval script and fill in your numbers.

| Metric | Baseline | After improvements |
|---|---|---|
| Hit-rate@k | TBD | TBD |
| MRR | TBD | TBD |
| Groundedness | TBD | TBD |

## Deploy
- AWS: ECR -> ECS Fargate / App Runner
- Azure: ACR -> Container Apps

## Security notes
- Demo credentials are for local use only.
- Change JWT_SECRET before real use.
- Never commit .env; use .env.example as a template.
- Retrieval is filtered by user role, so users only see documents they are allowed to access.

## Roadmap
- [ ] Hybrid search (BM25 + vectors) with reranking
- [ ] Azure Blob Storage + Azure OpenAI integration
- [ ] Streaming responses and a simple chat UI
- [ ] MCP server exposing retrieval as a tool
- [ ] Grafana dashboard for /metrics
- [ ] Incremental ingestion and file dedup
