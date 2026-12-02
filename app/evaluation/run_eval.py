import json
from pathlib import Path
from langchain_community.vectorstores import Chroma
from ..embeddings import get_embeddings
from .. import vectorstore, rag
from ..ingestion import to_chunks
from .metrics import groundedness, hit_rate, mrr

DATA = Path(__file__).resolve().parents[2] / "eval"


def main():
    vectorstore.reset_store(Chroma(collection_name="eval", embedding_function=get_embeddings()))
    for f in (DATA / "docs").glob("*.md"):
        vectorstore.get_store().add_documents(to_chunks(f.name, f.read_bytes(), ["viewer"]))
    cases = json.loads((DATA / "dataset.json").read_text())
    retrieved, expected, ground = [], [], []
    for c in cases:
        hits = rag.retrieve(c["question"], "viewer", k=4)
        retrieved.append([d.metadata["source"] for d, _ in hits])
        expected.append(c["expected_source"])
        res = rag.answer(c["question"], "viewer")
        ground.append(groundedness(res["answer"], [d.page_content for d, _ in hits]))
    print(json.dumps({
        "cases": len(cases),
        "hit_rate@4": round(hit_rate(retrieved, expected), 3),
        "mrr": round(mrr(retrieved, expected), 3),
        "groundedness": round(sum(ground) / len(ground), 3),
    }, indent=2))


if __name__ == "__main__":
    main()
