import logging
import time
from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import Response
from fastapi.security import OAuth2PasswordRequestForm
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel

from . import logging_conf, rag
from .ingestion import to_chunks
from .metrics import INGESTED_CHUNKS, NO_ANSWER, REQ_LATENCY, REQUESTS
from .security import USERS, create_token, current_user, require_roles
from .vectorstore import get_store

logging_conf.setup()
log = logging.getLogger("rag")
app = FastAPI(title="Enterprise RAG Knowledge Assistant")


@app.middleware("http")
async def observe(request: Request, call_next):
    t = time.time()
    resp = await call_next(request)
    dt = time.time() - t
    REQUESTS.labels(request.url.path, resp.status_code).inc()
    REQ_LATENCY.labels(request.url.path).observe(dt)
    log.info("request", extra={"extra_fields": {"path": request.url.path, "status": resp.status_code, "ms": round(dt * 1000, 1)}})
    return resp


class Query(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/auth/token")
def token(form: OAuth2PasswordRequestForm = Depends()):
    u = USERS.get(form.username)
    if not u or u["password"] != form.password:
        raise HTTPException(401, "Bad credentials")
    return {"access_token": create_token(form.username, u["role"]), "token_type": "bearer"}


@app.post("/ingest")
async def ingest(file: UploadFile = File(...), roles: str = Form("admin"),
                 user: dict = Depends(require_roles("admin", "analyst"))):
    role_list = [r.strip() for r in roles.split(",") if r.strip()]
    try:
        chunks = to_chunks(file.filename, await file.read(), role_list)
    except ValueError as e:
        raise HTTPException(400, str(e))
    if chunks:
        get_store().add_documents(chunks)
    INGESTED_CHUNKS.inc(len(chunks))
    log.info("ingested", extra={"extra_fields": {"file": file.filename, "chunks": len(chunks), "by": user["username"]}})
    return {"file": file.filename, "chunks": len(chunks), "roles": role_list}


@app.post("/query")
def query(q: Query, user: dict = Depends(current_user)):
    result = rag.answer(q.question, user["role"])
    if not result["citations"]:
        NO_ANSWER.inc()
    log.info("query", extra={"extra_fields": {"user": user["username"], "cites": len(result["citations"])}})
    return result
