# Enterprise RAG Knowledge Assistant

Production-style Retrieval-Augmented Generation service built with **FastAPI + LangChain + Chroma**.

## Features
- **Document ingestion**: PDF / DOCX / TXT / MD upload, chunking, metadata (source, page, allowed roles)
- **Retrieval**: vector search (Chroma) with role-based metadata filtering
- **Citations**: every answer returns source file, page and snippet
- **Access control**: JWT auth, roles (`admin`, `analyst`, `viewer`); docs tagged with allowed roles; filter applied at query time
- **Evaluation**: retrieval hit-rate / MRR and answer groundedness, run via `python -m app.evaluation.run_eval`
- **Monitoring**: Prometheus metrics at `/metrics`, structured JSON logs, per-request latency
- **Deployment**: Docker, docker-compose, AWS ECS/App Runner and Azure Container Apps notes

## Architecture
```
Client -> FastAPI (JWT/RBAC) -> Ingest pipeline -> Chroma
                             -> Retriever (role filter) -> LLM (LangChain) -> answer + citations
                             -> /metrics (Prometheus) + JSON logs
```

## Quick start
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # set OPENAI_API_KEY (or leave empty for offline fake embeddings/LLM)
uvicorn app.main:app --reload
```
Open http://localhost:8000/docs

With no API key the app uses a deterministic fake embedding + extractive answerer, so tests and demos run offline.

## API
| Method | Path | Description |
|---|---|---|
| POST | /auth/token | Get JWT (demo users in `app/security.py`) |
| POST | /ingest | Upload document (admin/analyst), form field `roles` |
| POST | /query | Ask a question, returns answer + citations |
| GET | /health | Liveness |
| GET | /metrics | Prometheus metrics |

## Example
```bash
TOKEN=$(curl -s -X POST localhost:8000/auth/token -d 'username=admin&password=admin123' | jq -r .access_token)
curl -H "Authorization: Bearer $TOKEN" -F file=@docs/sample.md -F roles=admin,analyst,viewer localhost:8000/ingest
curl -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"question":"What is the refund policy?"}' localhost:8000/query
```

## Evaluation
```bash
python -m app.evaluation.run_eval
```
Reports hit-rate@k, MRR and groundedness over `eval/dataset.json`.

## Deploy
- **AWS**: push image to ECR, run on ECS Fargate / App Runner, secrets in Secrets Manager, logs to CloudWatch.
- **Azure**: push to ACR, deploy to Azure Container Apps, secrets in Key Vault, logs to Log Analytics.

## Tests
```bash
pytest -q
```

> Demo credentials are for local use only. Replace `JWT_SECRET` and the user store before any real deployment.
