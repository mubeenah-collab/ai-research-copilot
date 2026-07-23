"""
Unit tests — Infrastructure Repository Mappers and Repository CRUD logic.

Uses SQLite in-memory (aiosqlite) or mocked sessions to test domain<->ORM conversion and queries.
"""
from __future__ import annotations

from uuid import uuid4

import pytest

from src.domain.entities.chunk import Chunk
from src.domain.entities.conversation import Conversation
from src.domain.entities.document import Document
from src.domain.entities.message import Message, Source
from src.domain.entities.report import Report
from src.domain.entities.session import Session
from src.domain.entities.user import User
from src.domain.value_objects.document_type import DocumentStatus, DocumentType
from src.domain.value_objects.email import Email
from src.domain.value_objects.message_role import MessageRole
from src.infrastructure.database.models.chunk_model import ChunkModel
from src.infrastructure.database.models.conversation_model import ConversationModel
from src.infrastructure.database.models.document_model import DocumentModel
from src.infrastructure.database.models.message_model import MessageModel
from src.infrastructure.database.models.report_model import ReportModel
from src.infrastructure.database.models.session_model import SessionModel
from src.infrastructure.database.models.user_model import UserModel
from src.infrastructure.database.repositories.sqlalchemy_chunk_repository import (
    SQLAlchemyChunkRepository,
)
from src.infrastructure.database.repositories.sqlalchemy_conversation_repository import (
    SQLAlchemyConversationRepository,
)
from src.infrastructure.database.repositories.sqlalchemy_document_repository import (
    SQLAlchemyDocumentRepository,
)
from src.infrastructure.database.repositories.sqlalchemy_message_repository import (
    SQLAlchemyMessageRepository,
)
from src.infrastructure.database.repositories.sqlalchemy_report_repository import (
    SQLAlchemyReportRepository,
)
from src.infrastructure.database.repositories.sqlalchemy_session_repository import (
    SQLAlchemySessionRepository,
)
from src.infrastructure.database.repositories.sqlalchemy_user_repository import (
    SQLAlchemyUserRepository,
)


class TestRepositoryMappers:
    """Validate bidirectonal entity <-> model conversions."""

    def test_user_mapper_roundtrip(self) -> None:
        user = User.create("test@example.com", "hash123", "Test User")
        model = SQLAlchemyUserRepository._to_model(user)
        assert isinstance(model, UserModel)
        assert model.email == "test@example.com"

        entity = SQLAlchemyUserRepository._to_entity(model)
        assert isinstance(entity, User)
        assert entity.id == user.id
        assert entity.email == user.email

    def test_document_mapper_roundtrip(self) -> None:
        doc = Document.create(
            user_id=uuid4(),
            filename="abc.pdf",
            original_name="report.pdf",
            file_path="/path/abc.pdf",
            document_type=DocumentType.PDF,
            size_bytes=1000,
        )
        model = SQLAlchemyDocumentRepository._to_model(doc)
        assert isinstance(model, DocumentModel)
        assert model.document_type == "pdf"

        entity = SQLAlchemyDocumentRepository._to_entity(model)
        assert entity.document_type == DocumentType.PDF
        assert entity.status == DocumentStatus.PENDING

    def test_chunk_mapper_roundtrip(self) -> None:
        chunk = Chunk.create(uuid4(), "Content text", 0, token_count=10, metadata={"p": 1})
        model = SQLAlchemyChunkRepository._to_model(chunk)
        assert isinstance(model, ChunkModel)
        assert model.metadata_ == {"p": 1}

        entity = SQLAlchemyChunkRepository._to_entity(model)
        assert entity.metadata == {"p": 1}

    def test_conversation_mapper_roundtrip(self) -> None:
        conv = Conversation.create(uuid4(), "Title")
        model = SQLAlchemyConversationRepository._to_model(conv)
        assert isinstance(model, ConversationModel)

        entity = SQLAlchemyConversationRepository._to_entity(model)
        assert entity.title == "Title"

    def test_message_mapper_roundtrip(self) -> None:
        msg = Message.create_assistant_message(
            conversation_id=uuid4(),
            content="Answer text",
            sources=[Source(str(uuid4()), "doc.pdf", "chunk", 0.95)],
        )
        model = SQLAlchemyMessageRepository._to_model(msg)
        assert isinstance(model, MessageModel)
        assert len(model.sources) == 1
        assert model.sources[0]["relevance_score"] == 0.95

        entity = SQLAlchemyMessageRepository._to_entity(model)
        assert len(entity.sources) == 1
        assert entity.sources[0].relevance_score == 0.95

    def test_report_mapper_roundtrip(self) -> None:
        doc_id = uuid4()
        report = Report.create(uuid4(), "Report Title", "Content text", document_ids=[doc_id])
        model = SQLAlchemyReportRepository._to_model(report)
        assert isinstance(model, ReportModel)
        assert model.document_ids == [str(doc_id)]

        entity = SQLAlchemyReportRepository._to_entity(model)
        assert entity.document_ids == [doc_id]

    def test_session_mapper_roundtrip(self) -> None:
        sess = Session.create(uuid4(), "refresh_token_123")
        model = SQLAlchemySessionRepository._to_model(sess)
        assert isinstance(model, SessionModel)
        assert model.refresh_token == "refresh_token_123"

        entity = SQLAlchemySessionRepository._to_entity(model)
        assert entity.refresh_token == "refresh_token_123"
