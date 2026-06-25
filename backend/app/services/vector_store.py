from __future__ import annotations
import logging
from langchain_community.vectorstores import Chroma
from langchain.schema import Document
from app.services.embedding_service import get_embedding_function
from app.services.cookbook_loader import load_cookbooks

logger = logging.getLogger(__name__)

_vector_store: Chroma | None = None


def get_vector_store() -> Chroma:
    global _vector_store
    if _vector_store is None:
        _vector_store = _build_vector_store()
    return _vector_store


def _build_vector_store() -> Chroma:
    logger.info("Building vector store from cookbooks...")
    docs = load_cookbooks()
    logger.info(f"Loaded {len(docs)} document chunks from cookbooks")

    embeddings = get_embedding_function()
    store = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        collection_name="historical_cookbooks",
    )
    logger.info("Vector store ready")
    return store


def similarity_search(query: str, k: int = 5) -> list[Document]:
    store = get_vector_store()
    return store.similarity_search_with_relevance_scores(query, k=k)
