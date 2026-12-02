import io
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from .config import settings


def extract(filename: str, data: bytes):
    """Return list of (page_number, text)."""
    name = filename.lower()
    if name.endswith(".pdf"):
        from pypdf import PdfReader
        r = PdfReader(io.BytesIO(data))
        return [(i + 1, p.extract_text() or "") for i, p in enumerate(r.pages)]
    if name.endswith(".docx"):
        import docx
        d = docx.Document(io.BytesIO(data))
        return [(1, "\n".join(p.text for p in d.paragraphs))]
    if name.endswith((".txt", ".md")):
        return [(1, data.decode("utf-8", errors="ignore"))]
    raise ValueError(f"Unsupported file type: {filename}")


def to_chunks(filename: str, data: bytes, roles: list[str]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size, chunk_overlap=settings.chunk_overlap
    )
    docs = []
    for page, text in extract(filename, data):
        for i, chunk in enumerate(splitter.split_text(text)):
            meta = {"source": filename, "page": page, "chunk": i}
            for r in roles:  # Chroma metadata must be scalar: one boolean flag per role
                meta[f"role_{r}"] = True
            docs.append(Document(page_content=chunk, metadata=meta))
    return docs
