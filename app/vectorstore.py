from langchain_community.vectorstores import Chroma
from .config import settings
from .embeddings import get_embeddings

_store = None


def get_store():
    global _store
    if _store is None:
        _store = Chroma(
            collection_name="kb",
            embedding_function=get_embeddings(),
            persist_directory=settings.chroma_dir,
        )
    return _store


def reset_store(store=None):
    global _store
    _store = store
