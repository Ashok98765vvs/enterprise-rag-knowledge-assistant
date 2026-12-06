# Enterprise RAG Knowledge Assistant

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green) ![Status](https://img.shields.io/badge/status-portfolio%20project-orange) ![FastAPI](https://img.shields.io/badge/FastAPI-009688)

> Ask questions about your company documents and get answers with citations, while role-based access keeps restricted documents out of reach.

## Problem and solution
Company knowledge sits in PDFs and handbooks that people cannot search well, and a plain chatbot can leak documents a user should not see. This service indexes your files, retrieves only the passages the caller's role is allowed to read, and answers from those passages with file, page and snippet citations.

## Architecture

```mermaid
flowchart LR
  D[Documents: PDF, DOCX, TXT, MD] --> C[Chunking]
  C --> E[Embeddings]
  E --> V[(Chroma vector store)]
  Q[User question + JWT role] --> R[Retriever with role filter]
  V --> R
  R --> L[LLM, or extractive offline mode]
  L --> A[Answer + citations]
```

More detail: [docs/architecture.md](docs/architecture.md)

## Tech stack
| Layer | Technology |
|---|---|
| API | FastAPI 0.115, Uvicorn |
| RAG | LangChain 0.3, langchain-text-splitters |
| Vector store | ChromaDB 0.5.5 |
| LLM and embeddings | OpenAI (gpt-4o-mini, optional); offline hashed embeddings when no key is set |
| Auth | JWT (PyJWT) with admin, analyst and viewer roles |
| Parsing | pypdf, python-docx |
| Observability | prometheus-client metrics, JSON logs |
| Quality | pytest, hit-rate, MRR and groundedness evaluation |
| Delivery | Docker, docker-compose, GitHub Actions |

## Features
- Upload PDF, DOCX, TXT and MD files
- Semantic search with citations (file, page, snippet, score)
- Role-based retrieval: users only see documents tagged for their role
- Offline demo mode that needs no API key (extractive answers, not LLM-generated)
- Evaluation script for hit-rate, MRR and groundedness
- Prometheus metrics and structured JSON logs
- Container and AWS/Azure deployment notes

## Demo
Generate the screenshots and sample output from your own run (about 2 minutes):

```bash
uvicorn app.main:app                       # terminal 1
pip install matplotlib && python scripts/capture_demo.py   # terminal 2
```

This writes `docs/sample_output.txt`, `docs/images/01-run.png` (ingest) and `docs/images/02-query-result.png` (questions and cited answers). Then add them here:

<!-- TODO after running: ![Ingest run](docs/images/01-run.png) ![Query result](docs/images/02-query-result.png) and paste one real Q&A block from docs/sample_output.txt -->

## Quick start
```bash
git clone https://github.com/Ashok98765vvs/enterprise-rag-knowledge-assistant.git
cd enterprise-rag-knowledge-assistant
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # add OPENAI_API_KEY, or leave empty for offline demo mode
uvicorn app.main:app --reload
```
Open http://localhost:8000/docs. Demo logins (local use only): admin / admin123, analyst / analyst123, viewer / viewer123.

Configuration (`.env`): `OPENAI_API_KEY` (optional), `JWT_SECRET`, `CHROMA_DIR`, `TOP_K`. Defaults for chunk size (800) and overlap (100) live in `app/config.py`.

## Project structure
```
.
├── app/
│   ├── main.py          # FastAPI routes, auth, metrics middleware
│   ├── rag.py           # retrieval with role filter, answer + citations
│   ├── ingestion.py     # parsing and chunking
│   ├── embeddings.py    # OpenAI or offline embeddings
│   ├── vectorstore.py   # Chroma wrapper
│   ├── security.py      # JWT and roles
│   ├── metrics.py, logging_conf.py, config.py
│   └── evaluation/      # hit-rate, MRR, groundedness
├── eval/                # sample documents and question set
├── scripts/capture_demo.py
├── tests/test_api.py
├── docs/
├── Dockerfile, docker-compose.yml, requirements.txt
└── .github/workflows/ci.yml
```

## Evaluation and results
The repo ships 3 sample documents (`eval/docs`) and 3 labelled questions (`eval/dataset.json`). Run `python -m app.evaluation.run_eval` and `pytest -q`, then record the measured hit-rate, MRR, groundedness and latency here. No numbers are claimed until they come from a real run.

## Roadmap
- [ ] Hybrid search (BM25 + vectors) with reranking
- [ ] Azure Blob Storage and Azure OpenAI integration
- [ ] Streaming responses and a simple chat UI
- [ ] MCP server exposing retrieval as a tool
- [ ] Grafana dashboard for the metrics endpoint
- [ ] Hashed passwords and an external identity provider

## Author
**Ashok** - Data and AI engineer | [GitHub](https://github.com/Ashok98765vvs) | [LinkedIn](https://www.linkedin.com/in/YOUR-HANDLE) (replace with your profile URL)

License: MIT
