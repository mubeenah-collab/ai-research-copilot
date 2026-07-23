"""
Unit tests — ChromaVectorRepository.

Tests ChromaVectorRepository using ChromaDB in-process PersistentClient / EphemeralClient.
"""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from src.config.chroma_config import ChromaConfig
from src.domain.repositories.i_vector_repository import RetrievedChunk
from src.infrastructure.vector_store.chroma_vector_repository import (
    ChromaVectorRepository,
)


@pytest.fixture
def mock_chroma_config() -> ChromaConfig:
    return ChromaConfig(
        host="localhost",
        port=8001,
        collection_name="test_collection",
        persist_directory="./test_chroma_db",
        use_http_client=False,
    )


class TestChromaVectorRepository:

    @patch("src.infrastructure.vector_store.chroma_vector_repository.get_chroma_client")
    def test_upsert_and_count(self, mock_get_client, mock_chroma_config: ChromaConfig) -> None:
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_client.get_or_create_collection.return_value = mock_collection
        mock_get_client.return_value = mock_client

        repo = ChromaVectorRepository(config=mock_chroma_config)

        # Empty upsert
        import asyncio
        asyncio.run(repo.upsert([], [], [], []))
        mock_collection.upsert.assert_not_called()

        # Non-empty upsert
        asyncio.run(
            repo.upsert(
                ids=["chunk-1"],
                embeddings=[[0.1, 0.2, 0.3]],
                documents=["some text"],
                metadatas=[{"document_id": "doc-1"}],
            )
        )
        mock_collection.upsert.assert_called_once_with(
            ids=["chunk-1"],
            embeddings=[[0.1, 0.2, 0.3]],
            documents=["some text"],
            metadatas=[{"document_id": "doc-1"}],
        )

    @patch("src.infrastructure.vector_store.chroma_vector_repository.get_chroma_client")
    def test_similarity_search_mapping(
        self, mock_get_client, mock_chroma_config: ChromaConfig
    ) -> None:
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_client.get_or_create_collection.return_value = mock_collection
        mock_get_client.return_value = mock_client

        mock_collection.query.return_value = {
            "ids": [["c-1", "c-2"]],
            "documents": [["doc content 1", "doc content 2"]],
            "metadatas": [
                [{"document_id": "d-1", "filename": "f1.pdf", "chunk_index": 0},
                 {"document_id": "d-1", "filename": "f1.pdf", "chunk_index": 1}]
            ],
            "distances": [[0.1, 0.3]],
        }

        repo = ChromaVectorRepository(config=mock_chroma_config)

        import asyncio
        results = asyncio.run(
            repo.similarity_search(
                query_embedding=[0.1, 0.2],
                n_results=2,
            )
        )

        assert len(results) == 2
        assert isinstance(results[0], RetrievedChunk)
        assert results[0].chunk_id == "c-1"
        assert results[0].relevance_score == 0.9  # 1.0 - 0.1
        assert results[1].relevance_score == 0.7  # 1.0 - 0.3

    @patch("src.infrastructure.vector_store.chroma_vector_repository.get_chroma_client")
    def test_delete_by_document_id(
        self, mock_get_client, mock_chroma_config: ChromaConfig
    ) -> None:
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_client.get_or_create_collection.return_value = mock_collection
        mock_get_client.return_value = mock_client

        repo = ChromaVectorRepository(config=mock_chroma_config)

        import asyncio
        asyncio.run(repo.delete_by_document_id("doc-123"))
        mock_collection.delete.assert_called_once_with(where={"document_id": "doc-123"})
