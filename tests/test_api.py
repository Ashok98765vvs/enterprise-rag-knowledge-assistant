import pytest
from fastapi.testclient import TestClient
from langchain_community.vectorstores import Chroma
from app import vectorstore
from app.embeddings import FakeEmbeddings
from app.main import app


@pytest.fixture()
def client():
    vectorstore.reset_store(Chroma(collection_name="t", embedding_function=FakeEmbeddings()))
    return TestClient(app)


def tok(client, u, p):
    return {"Authorization": "Bearer " + client.post("/auth/token", data={"username": u, "password": p}).json()["access_token"]}


def test_requires_auth(client):
    assert client.post("/query", json={"question": "x"}).status_code == 401


def test_viewer_cannot_ingest(client):
    h = tok(client, "viewer", "viewer123")
    r = client.post("/ingest", headers=h, files={"file": ("a.md", b"hello")}, data={"roles": "viewer"})
    assert r.status_code == 403


def test_ingest_query_with_citations_and_rbac(client):
    admin = tok(client, "admin", "admin123")
    client.post("/ingest", headers=admin, files={"file": ("secret.md", b"The launch codename is Falcon.")}, data={"roles": "admin"})
    ok = client.post("/query", headers=admin, json={"question": "launch codename"}).json()
    assert ok["citations"] and ok["citations"][0]["source"] == "secret.md"
    viewer = tok(client, "viewer", "viewer123")
    denied = client.post("/query", headers=viewer, json={"question": "launch codename"}).json()
    assert denied["citations"] == []
