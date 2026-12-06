"""Capture a real demo run against a locally running server.

Terminal 1:  uvicorn app.main:app
Terminal 2:  pip install matplotlib && python scripts/capture_demo.py

Writes docs/sample_output.txt and docs/images/01-run.png, 02-query-result.png from the real responses.
"""
import json
import pathlib
import statistics
import sys
import textwrap
import time

import httpx

BASE = "http://localhost:8000"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
lines = []


def log(s=""):
    print(s)
    lines.append(s)


def render(chunk, path, title):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed, skipping", path.name)
        return
    wrapped = []
    for ln in chunk:
        wrapped.extend(textwrap.wrap(ln, 110, subsequent_indent="    ") or [""])
    h = max(2.5, 0.22 * len(wrapped) + 0.9)
    fig = plt.figure(figsize=(12, h), facecolor="#0d1117")
    fig.text(0.015, 1 - 0.35 / h, title, color="#58a6ff", family="monospace", fontsize=10, va="top")
    fig.text(0.015, 1 - 0.8 / h, "\n".join(wrapped), color="#e6edf3", family="monospace", fontsize=9, va="top")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", path)


def main():
    c = httpx.Client(base_url=BASE, timeout=120)
    try:
        health = c.get("/health").json()
    except Exception as e:
        sys.exit(f"Server not reachable at {BASE}: {e}")
    log(f"GET /health -> {health}")
    r = c.post("/auth/token", data={"username": "admin", "password": "admin123"})
    r.raise_for_status()
    h = {"Authorization": "Bearer " + r.json()["access_token"]}
    log("POST /auth/token (admin) -> 200")
    total = 0
    docs = sorted((ROOT / "eval" / "docs").glob("*.md"))
    for f in docs:
        t = time.perf_counter()
        r = c.post("/ingest", headers=h, files={"file": (f.name, f.read_bytes())}, data={"roles": "admin,analyst,viewer"})
        r.raise_for_status()
        n = r.json()["chunks"]
        total += n
        log(f"POST /ingest {f.name} -> {n} chunks ({(time.perf_counter() - t) * 1000:.0f} ms)")
    log(f"Indexed {len(docs)} documents, {total} chunks")
    log()
    split_at = len(lines)
    qs = json.loads((ROOT / "eval" / "dataset.json").read_text())
    lat, hits = [], 0
    for q in qs:
        t = time.perf_counter()
        r = c.post("/query", headers=h, json={"question": q["question"]})
        r.raise_for_status()
        ms = (time.perf_counter() - t) * 1000
        lat.append(ms)
        d = r.json()
        top = d["citations"][0]["source"] if d["citations"] else None
        hits += top == q["expected_source"]
        log(f"Q: {q['question']}")
        log(f"A: {d['answer']}")
        for ct in d["citations"][:2]:
            log(f"   [{ct['id']}] {ct['source']} (page {ct['page']}, score {ct['score']}): {ct['snippet'][:80]!r}")
        log(f"   expected source: {q['expected_source']} | top-1 match: {top == q['expected_source']} | {ms:.0f} ms")
        log()
    log(f"Top-1 source hit: {hits}/{len(qs)} | latency p50 {statistics.median(lat):.0f} ms, max {max(lat):.0f} ms")
    OUT.mkdir(exist_ok=True)
    (OUT / "sample_output.txt").write_text("\n".join(lines) + "\n")
    print("wrote docs/sample_output.txt")
    render(lines[:split_at], OUT / "images" / "01-run.png", "$ python scripts/capture_demo.py  (ingest)")
    render(lines[split_at:], OUT / "images" / "02-query-result.png", "$ python scripts/capture_demo.py  (queries)")


if __name__ == "__main__":
    main()
