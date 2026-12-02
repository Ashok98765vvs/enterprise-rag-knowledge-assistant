from prometheus_client import Counter, Histogram

REQUESTS = Counter("http_requests_total", "HTTP requests", ["path", "status"])
REQ_LATENCY = Histogram("http_request_seconds", "Request latency", ["path"])
RETRIEVAL_LATENCY = Histogram("retrieval_seconds", "Vector retrieval latency")
LLM_LATENCY = Histogram("llm_seconds", "LLM generation latency")
INGESTED_CHUNKS = Counter("ingested_chunks_total", "Chunks ingested")
NO_ANSWER = Counter("no_answer_total", "Queries with no accessible context")
