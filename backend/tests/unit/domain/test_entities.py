"""
Unit tests — Domain Entities.

Tests all entity business methods, state-machine transitions,
factory classmethods, and computed properties.

Zero external dependencies — pure Python domain logic only.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

from src.domain.entities.chunk import Chunk
from src.domain.entities.conversation import Conversation
from src.domain.entities.document import Document
from src.domain.entities.message import Message, Source
from src.domain.entities.report import Report
from src.domain.entities.session import Session
from src.domain.entities.user import User
from src.domain.errors.validation_error import DomainValidationError
from src.domain.value_objects.document_type import DocumentStatus, DocumentType
from src.domain.value_objects.message_role import MessageRole


# ══════════════════════════════════════════════════════════════════════════════
# User
# ══════════════════════════════════════════════════════════════════════════════

class TestUser:

    def _make_user(self, email: str = "alice@example.com") -> User:
        return User.create(
            email=email,
            hashed_password="$2b$12$hashed",
            full_name="Alice Smith",
        )

    def test_create_generates_uuid(self) -> None:
        user = self._make_user()
        assert user.id is not None

    def test_email_is_normalised(self) -> None:
        user = self._make_user("ALICE@EXAMPLE.COM")
        assert user.email_str == "alice@example.com"

    def test_full_name_is_stripped(self) -> None:
        user = User.create("a@b.com", "hash", "  Bob  ")
        assert user.full_name == "Bob"

    def test_full_name_max_length_truncated(self) -> None:
        long_name = "X" * 200
        user = User.create("a@b.com", "hash", long_name)
        assert len(user.full_name) == 100

    def test_default_is_active(self) -> None:
        user = self._make_user()
        assert user.is_active is True

    def test_deactivate_sets_inactive(self) -> None:
        user = self._make_user()
        user.deactivate()
        assert user.is_active is False

    def test_deactivate_twice_raises(self) -> None:
        user = self._make_user()
        user.deactivate()
        with pytest.raises(DomainValidationError):
            user.deactivate()

    def test_activate_sets_active(self) -> None:
        user = self._make_user()
        user.deactivate()
        user.activate()
        assert user.is_active is True

    def test_activate_active_user_raises(self) -> None:
        user = self._make_user()
        with pytest.raises(DomainValidationError):
            user.activate()

    def test_update_full_name(self) -> None:
        user = self._make_user()
        old_updated_at = user.updated_at
        user.update_full_name("Bob Jones")
        assert user.full_name == "Bob Jones"
        assert user.updated_at >= old_updated_at

    def test_update_full_name_empty_raises(self) -> None:
        user = self._make_user()
        with pytest.raises(DomainValidationError):
            user.update_full_name("   ")

    def test_create_empty_name_raises(self) -> None:
        with pytest.raises(DomainValidationError):
            User.create("a@b.com", "hash", "")


# ══════════════════════════════════════════════════════════════════════════════
# Document
# ══════════════════════════════════════════════════════════════════════════════

class TestDocument:

    def _make_document(
        self,
        doc_type: DocumentType = DocumentType.PDF,
    ) -> Document:
        return Document.create(
            user_id=uuid4(),
            filename="abc123.pdf",
            original_name="report.pdf",
            file_path="/uploads/raw/abc123.pdf",
            document_type=doc_type,
            size_bytes=1024 * 1024,  # 1 MB
        )

    def test_create_generates_uuid(self) -> None:
        doc = self._make_document()
        assert doc.id is not None

    def test_initial_status_is_pending(self) -> None:
        doc = self._make_document()
        assert doc.status == DocumentStatus.PENDING

    def test_unknown_type_raises(self) -> None:
        with pytest.raises(DomainValidationError):
            Document.create(
                user_id=uuid4(),
                filename="bad.exe",
                original_name="bad.exe",
                file_path="/uploads/raw/bad.exe",
                document_type=DocumentType.UNKNOWN,
                size_bytes=100,
            )

    def test_state_machine_happy_path(self) -> None:
        doc = self._make_document()
        assert doc.status == DocumentStatus.PENDING
        doc.mark_processing()
        assert doc.status == DocumentStatus.PROCESSING
        doc.mark_completed(chunk_count=42)
        assert doc.status == DocumentStatus.COMPLETED
        assert doc.chunk_count == 42
        assert doc.error_message is None

    def test_mark_processing_wrong_state_raises(self) -> None:
        doc = self._make_document()
        doc.mark_processing()
        with pytest.raises(DomainValidationError):
            doc.mark_processing()   # cannot re-enter PROCESSING

    def test_mark_completed_wrong_state_raises(self) -> None:
        doc = self._make_document()
        with pytest.raises(DomainValidationError):
            doc.mark_completed(10)   # must be PROCESSING first

    def test_mark_failed_from_any_state(self) -> None:
        doc = self._make_document()
        doc.mark_failed("Disk full")
        assert doc.status == DocumentStatus.FAILED
        assert doc.error_message == "Disk full"

    def test_mark_failed_clears_after_completion(self) -> None:
        doc = self._make_document()
        doc.mark_processing()
        doc.mark_failed("OCR error")
        assert doc.status == DocumentStatus.FAILED

    def test_is_text_document_for_pdf(self) -> None:
        doc = self._make_document(DocumentType.PDF)
        assert doc.is_text_document is True
        assert doc.is_image_document is False

    def test_is_image_document(self) -> None:
        doc = self._make_document(DocumentType.IMAGE)
        assert doc.is_image_document is True
        assert doc.is_text_document is False

    def test_size_mb_calculation(self) -> None:
        doc = self._make_document()
        assert doc.size_mb == 1.0

    def test_is_processed_only_when_completed(self) -> None:
        doc = self._make_document()
        assert doc.is_processed is False
        doc.mark_processing()
        doc.mark_completed(5)
        assert doc.is_processed is True


# ══════════════════════════════════════════════════════════════════════════════
# Chunk
# ══════════════════════════════════════════════════════════════════════════════

class TestChunk:

    def test_create_generates_uuid(self) -> None:
        chunk = Chunk.create(uuid4(), "Some content", 0)
        assert chunk.id is not None

    def test_is_empty_on_whitespace(self) -> None:
        chunk = Chunk.create(uuid4(), "   ", 0)
        assert chunk.is_empty is True

    def test_is_not_empty_on_content(self) -> None:
        chunk = Chunk.create(uuid4(), "Real content here.", 0)
        assert chunk.is_empty is False

    def test_chroma_id_is_string(self) -> None:
        chunk = Chunk.create(uuid4(), "text", 0)
        assert isinstance(chunk.chroma_id(), str)

    def test_vector_metadata_includes_required_fields(self) -> None:
        doc_id = uuid4()
        chunk = Chunk.create(doc_id, "text", 3, token_count=50, metadata={"page": 7})
        meta = chunk.to_vector_metadata()
        assert meta["chunk_id"] == str(chunk.id)
        assert meta["document_id"] == str(doc_id)
        assert meta["chunk_index"] == 3
        assert meta["token_count"] == 50
        assert meta["page"] == 7

    def test_char_count(self) -> None:
        chunk = Chunk.create(uuid4(), "hello world", 0)
        assert chunk.char_count == 11


# ══════════════════════════════════════════════════════════════════════════════
# Conversation
# ══════════════════════════════════════════════════════════════════════════════

class TestConversation:

    def test_create_with_title(self) -> None:
        conv = Conversation.create(uuid4(), "My Chat")
        assert conv.title == "My Chat"

    def test_create_without_title_defaults(self) -> None:
        conv = Conversation.create(uuid4())
        assert conv.title == "New Conversation"

    def test_create_empty_title_defaults(self) -> None:
        conv = Conversation.create(uuid4(), "   ")
        assert conv.title == "New Conversation"

    def test_title_truncated_to_200(self) -> None:
        conv = Conversation.create(uuid4(), "A" * 300)
        assert len(conv.title) == 200

    def test_update_title(self) -> None:
        conv = Conversation.create(uuid4(), "Old Title")
        old_ts = conv.updated_at
        conv.update_title("New Title")
        assert conv.title == "New Title"
        assert conv.updated_at >= old_ts

    def test_update_empty_title_raises(self) -> None:
        conv = Conversation.create(uuid4(), "Chat")
        with pytest.raises(DomainValidationError):
            conv.update_title("")

    def test_touch_updates_timestamp(self) -> None:
        conv = Conversation.create(uuid4(), "Chat")
        old_ts = conv.updated_at
        conv.touch()
        assert conv.updated_at >= old_ts


# ══════════════════════════════════════════════════════════════════════════════
# Message
# ══════════════════════════════════════════════════════════════════════════════

class TestMessage:

    def test_create_user_message_role(self) -> None:
        msg = Message.create_user_message(uuid4(), "Hello!")
        assert msg.role == MessageRole.USER

    def test_create_assistant_message_role(self) -> None:
        msg = Message.create_assistant_message(uuid4(), "Hi there!")
        assert msg.role == MessageRole.ASSISTANT

    def test_create_system_message_role(self) -> None:
        msg = Message.create_system_message(uuid4(), "You are a helpful AI.")
        assert msg.role == MessageRole.SYSTEM

    def test_user_message_with_image(self) -> None:
        msg = Message.create_user_message(uuid4(), "Describe this", "/uploads/img.png")
        assert msg.has_image is True
        assert msg.is_multimodal is True

    def test_user_message_without_image_not_multimodal(self) -> None:
        msg = Message.create_user_message(uuid4(), "No image here")
        assert msg.has_image is False
        assert msg.is_multimodal is False

    def test_assistant_message_with_image_is_not_multimodal(self) -> None:
        """Multimodal only applies to USER messages."""
        msg = Message.create_assistant_message(uuid4(), "response")
        msg.image_path = "/some/path.png"
        assert msg.is_multimodal is False

    def test_has_sources_false_by_default(self) -> None:
        msg = Message.create_assistant_message(uuid4(), "response")
        assert msg.has_sources is False

    def test_add_source(self) -> None:
        msg = Message.create_assistant_message(uuid4(), "response")
        source = Source(
            document_id=str(uuid4()),
            document_name="doc.pdf",
            chunk_content="Relevant excerpt...",
            relevance_score=0.92,
        )
        msg.add_source(source)
        assert msg.has_sources is True
        assert len(msg.sources) == 1

    def test_top_source_returns_highest_score(self) -> None:
        msg = Message.create_assistant_message(uuid4(), "response")
        s1 = Source(str(uuid4()), "a.pdf", "...", 0.75)
        s2 = Source(str(uuid4()), "b.pdf", "...", 0.95)
        s3 = Source(str(uuid4()), "c.pdf", "...", 0.80)
        msg.add_source(s1)
        msg.add_source(s2)
        msg.add_source(s3)
        assert msg.top_source == s2

    def test_top_source_none_when_no_sources(self) -> None:
        msg = Message.create_assistant_message(uuid4(), "response")
        assert msg.top_source is None

    def test_source_is_frozen(self) -> None:
        source = Source(str(uuid4()), "doc.pdf", "text", 0.9)
        with pytest.raises((AttributeError, TypeError)):
            source.relevance_score = 0.5  # type: ignore[misc]


# ══════════════════════════════════════════════════════════════════════════════
# Report
# ══════════════════════════════════════════════════════════════════════════════

class TestReport:

    def test_create_report(self) -> None:
        report = Report.create(uuid4(), "Q3 Analysis", "## Summary\nDetailed content...")
        assert report.title == "Q3 Analysis"
        assert report.word_count > 0

    def test_empty_title_raises(self) -> None:
        with pytest.raises(DomainValidationError):
            Report.create(uuid4(), "  ", "content")

    def test_empty_content_raises(self) -> None:
        with pytest.raises(DomainValidationError):
            Report.create(uuid4(), "Title", "  ")

    def test_word_count(self) -> None:
        report = Report.create(uuid4(), "T", "one two three four five")
        assert report.word_count == 5

    def test_has_summary(self) -> None:
        report = Report.create(uuid4(), "T", "content", summary="Short summary")
        assert report.has_summary is True

    def test_no_summary_by_default(self) -> None:
        report = Report.create(uuid4(), "T", "content")
        assert report.has_summary is False

    def test_update_content(self) -> None:
        report = Report.create(uuid4(), "T", "old content")
        report.update_content("new content", "new summary")
        assert "new" in report.content
        assert report.summary == "new summary"

    def test_source_document_count(self) -> None:
        ids = [uuid4(), uuid4(), uuid4()]
        report = Report.create(uuid4(), "T", "content", document_ids=ids)
        assert report.source_document_count == 3


# ══════════════════════════════════════════════════════════════════════════════
# Session
# ══════════════════════════════════════════════════════════════════════════════

class TestSession:

    def test_create_is_valid(self) -> None:
        session = Session.create(uuid4(), "refresh-token-abc", expire_days=7)
        assert session.is_valid() is True
        assert session.is_expired() is False
        assert session.is_revoked is False

    def test_revoke_invalidates(self) -> None:
        session = Session.create(uuid4(), "token", expire_days=7)
        session.revoke()
        assert session.is_revoked is True
        assert session.is_valid() is False

    def test_revoke_is_idempotent(self) -> None:
        session = Session.create(uuid4(), "token", expire_days=7)
        session.revoke()
        session.revoke()   # should not raise
        assert session.is_revoked is True

    def test_expired_session_is_invalid(self) -> None:
        session = Session.create(uuid4(), "token", expire_days=0)
        # expire_days=0 means expires_at = now + 0 days = already expired
        assert session.is_expired() is True
        assert session.is_valid() is False

    def test_remaining_seconds_positive_for_fresh_session(self) -> None:
        session = Session.create(uuid4(), "token", expire_days=7)
        assert session.remaining_seconds > 0

    def test_remaining_seconds_zero_for_expired_session(self) -> None:
        session = Session.create(uuid4(), "token", expire_days=0)
        assert session.remaining_seconds == 0.0

    def test_remaining_days_approximately_7(self) -> None:
        session = Session.create(uuid4(), "token", expire_days=7)
        assert 6.9 < session.remaining_days <= 7.0

    def test_expires_at_is_utc_aware(self) -> None:
        session = Session.create(uuid4(), "token", expire_days=7)
        assert session.expires_at.tzinfo is not None


# ══════════════════════════════════════════════════════════════════════════════
# RetrievedChunk (domain value object from IVectorRepository)
# ══════════════════════════════════════════════════════════════════════════════

class TestRetrievedChunk:

    def test_create_with_defaults(self) -> None:
        from src.domain.repositories.i_vector_repository import RetrievedChunk
        chunk = RetrievedChunk(
            chunk_id="abc",
            document_id="doc-1",
            document_name="report.pdf",
            content="Relevant content...",
            relevance_score=0.88,
        )
        assert chunk.chunk_id == "abc"
        assert chunk.metadata == {}

    def test_frozen(self) -> None:
        from src.domain.repositories.i_vector_repository import RetrievedChunk
        chunk = RetrievedChunk("a", "b", "c", "text", 0.9)
        with pytest.raises((AttributeError, TypeError)):
            chunk.relevance_score = 0.1  # type: ignore[misc]
