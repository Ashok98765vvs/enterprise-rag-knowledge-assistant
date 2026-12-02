import time
from .config import settings
from .vectorstore import get_store
from .metrics import RETRIEVAL_LATENCY, LLM_LATENCY


def retrieve(question: str, role: str, k: int | None = None):
    """Access control: only chunks tagged for the caller's role are searchable."""
    k = k or settings.top_k
    t = time.time()
    hits = get_store().similarity_search_with_relevance_scores(
        question, k=k, filter={f"role_{role}": True}
    )
    RETRIEVAL_LATENCY.observe(time.time() - t)
    return hits


def _extractive(question: str, docs):
    return " ".join(d.page_content.strip().split("\n")[0] for d in docs[:2]) if docs else ""


def answer(question: str, role: str) -> dict:
    hits = retrieve(question, role)
    docs = [d for d, _ in hits]
    if not docs:
        return {"answer": "I could not find this in the documents you can access.", "citations": []}
    t = time.time()
    if settings.openai_api_key:
        from langchain_openai import ChatOpenAI
        from langchain_core.prompts import ChatPromptTemplate
        ctx = "\n\n".join(f"[{i+1}] {d.page_content}" for i, d in enumerate(docs))
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Answer ONLY from the context. Cite sources like [1]. If unknown, say so."),
            ("human", "Context:\n{ctx}\n\nQuestion: {q}"),
        ])
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=settings.openai_api_key)
        text = (prompt | llm).invoke({"ctx": ctx, "q": question}).content
    else:
        text = _extractive(question, docs)
    LLM_LATENCY.observe(time.time() - t)
    cites = [
        {"id": i + 1, "source": d.metadata["source"], "page": d.metadata["page"],
         "snippet": d.page_content[:200], "score": round(float(s), 3)}
        for i, (d, s) in enumerate(hits)
    ]
    return {"answer": text, "citations": cites}
