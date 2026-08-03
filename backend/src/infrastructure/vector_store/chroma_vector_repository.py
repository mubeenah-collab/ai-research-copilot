"""
ChromaVectorRepository — Infrastructure Layer.

Concrete implementation of IVectorRepository using ChromaDB.
Handles vector embedding storage, semantic similarity search, and collection management.
"""
from __future__ import annotations

from typing import Any

from src.config.chroma_config import ChromaConfig, get_chroma_config
from src.domain.repositories.i_vector_repository import (
    IVectorRepository,
    RetrievedChunk,
)
from src.infrastructure.logging.logger import get_logger
from src.infrastructure.vector_store.chroma_client import get_chroma_client

logger = get_logger(__name__)


class ChromaVectorRepository(IVectorRepository):
    """ChromaDB implementation of IVectorRepository."""

    def __init__(self, config: ChromaConfig | None = None) -> None:
        self._config = config or get_chroma_config()
        self._client = get_chroma_client(self._config)
        self._collection = self._get_or_create_collection()

    def _get_or_create_collection(self) -> Any:
        """Get or create the configured ChromaDB collection."""
        try:
            return self._client.get_or_create_collection(
                name=self._config.collection_name,
                metadata={"hnsw:space": "cosine"},
            )
        except Exception as exc:
            logger.warning(
                "ChromaDB collection creation failed on primary client (%s). "
                "Falling back to embedded PersistentClient at %s",
                str(exc),
                self._config.persist_directory,
            )
            import chromadb
            from chromadb.config import Settings as ChromaSettings

            self._client = chromadb.PersistentClient(
                path=self._config.persist_directory,
                settings=ChromaSettings(anonymized_telemetry=False),
            )
            return self._client.get_or_create_collection(
                name=self._config.collection_name,
                metadata={"hnsw:space": "cosine"},
            )

    async def upsert(
        self,
        ids: list[str],
        embeddings: list[list[float]],
        documents: list[str],
        metadatas: list[dict],
    ) -> None:
        """Store or update vector embeddings in ChromaDB."""
        if not ids:
            return

        # ChromaDB upsert takes ids, embeddings, documents, metadatas
        self._collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )
        logger.debug(
            "Upserted %d embeddings to collection %s",
            len(ids),
            self._config.collection_name,
        )

    async def similarity_search(
        self,
        query_embedding: list[float],
        n_results: int,
        filter_metadata: dict | None = None,
    ) -> list[RetrievedChunk]:
        """Perform cosine similarity search against ChromaDB."""
        kwargs: dict[str, Any] = {
            "query_embeddings": [query_embedding],
            "n_results": n_results,
            "include": ["documents", "metadatas", "distances"],
        }
        if filter_metadata:
            kwargs["where"] = filter_metadata

        results = self._collection.query(**kwargs)

        retrieved: list[RetrievedChunk] = []
        if not results or not results.get("ids") or not results["ids"][0]:
            return retrieved

        ids = results["ids"][0]
        docs = results["documents"][0] if results.get("documents") else []
        metas = results["metadatas"][0] if results.get("metadatas") else []
        distances = results["distances"][0] if results.get("distances") else []

        for i in range(len(ids)):
            meta = metas[i] if i < len(metas) else {}
            dist = distances[i] if i < len(distances) else 1.0
            # Cosine distance to similarity score: similarity = 1.0 - distance
            similarity = max(0.0, min(1.0, 1.0 - float(dist)))

            retrieved.append(
                RetrievedChunk(
                    chunk_id=ids[i],
                    document_id=str(meta.get("document_id", "")),
                    document_name=str(meta.get("document_name", meta.get("filename", "unknown"))),
                    content=docs[i] if i < len(docs) else "",
                    relevance_score=round(similarity, 4),
                    chunk_index=int(meta.get("chunk_index", 0)),
                    page_number=meta.get("page_number"),
                    metadata=meta,
                )
            )

        # Sort by relevance_score descending
        retrieved.sort(key=lambda r: r.relevance_score, reverse=True)
        return retrieved

    async def delete_by_document_id(self, document_id: str) -> None:
        """Delete all chunks for a given document from ChromaDB."""
        self._collection.delete(where={"document_id": document_id})
        logger.debug("Deleted vectors for document_id %s", document_id)

    async def get_collection_count(self) -> int:
        """Return total count of vectors in collection."""
        return self._collection.count()
