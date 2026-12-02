import hashlib
import math
from langchain_core.embeddings import Embeddings
from .config import settings


class FakeEmbeddings(Embeddings):
    """Deterministic hashed bag-of-words embeddings for offline demos/tests."""

    dim = 256

    def _vec(self, text: str):
        v = [0.0] * self.dim
        for tok in text.lower().split():
            tok = tok.strip(".,;:!?()[]\"'")
            if tok:
                v[int(hashlib.md5(tok.encode()).hexdigest(), 16) % self.dim] += 1.0
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / n for x in v]

    def embed_documents(self, texts):
        return [self._vec(t) for t in texts]

    def embed_query(self, text):
        return self._vec(text)


def get_embeddings() -> Embeddings:
    if settings.openai_api_key:
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(api_key=settings.openai_api_key)
    return FakeEmbeddings()
