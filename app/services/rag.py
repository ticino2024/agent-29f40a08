"""Retrieval Augmented Generation utilities."""

from __future__ import annotations

from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
from langchain_community.embeddings import FakeEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings

from app.core.config import get_settings
from app.core.logging_config import get_logger

settings = get_settings()
logger = get_logger(__name__)

_vectorstore: Chroma | None = None


def get_vectorstore() -> Chroma:
    """Cache and return the Chroma vector store instance."""
    global _vectorstore
    if _vectorstore is None:
        settings.vector_store_path.mkdir(parents=True, exist_ok=True)
        if settings.openai_api_key:
            embeddings = OpenAIEmbeddings(
                model=settings.embedding_model, api_key=settings.openai_api_key
            )
        else:  # pragma: no cover - exercised in tests
            embeddings = FakeEmbeddings(size=1536)
        _vectorstore = Chroma(
            collection_name=settings.chroma_collection,
            embedding_function=embeddings,
            persist_directory=str(settings.vector_store_path),
        )
    return _vectorstore


def ingest_documents(path: Path | None = None) -> int:
    """Load plain-text knowledge base documents into the vector store."""
    base_path = path or settings.rag_source_dir
    if not base_path.exists():
        logger.warning(
            "Skipping ingestion; knowledge base missing", path=str(base_path)
        )
        return 0

    docs: list[Document] = []
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)

    for file_path in base_path.rglob("*.txt"):
        loader = TextLoader(str(file_path), encoding="utf-8")
        file_docs = loader.load()
        docs.extend(splitter.split_documents(file_docs))

    if docs:
        logger.info("Ingesting documents into Chroma", count=len(docs))
        get_vectorstore().add_documents(docs)
    return len(docs)


def search_knowledge_base(query: str, k: int = 4) -> list[dict]:
    """Perform semantic similarity search and return metadata for prompts."""
    store = get_vectorstore()
    results = store.similarity_search(query, k=k)
    return [
        {"content": doc.page_content, "source": doc.metadata.get("source")}
        for doc in results
    ]
