"""
Unit tests — Domain Value Objects.

Tests Email validation and normalisation, DocumentType routing properties
and extension mapping, DocumentStatus state helpers, and MessageRole properties.

Zero external dependencies — runs without a database or API key.
"""
from __future__ import annotations

import pytest

from src.domain.value_objects.document_type import DocumentStatus, DocumentType
from src.domain.value_objects.email import Email
from src.domain.value_objects.message_role import MessageRole


# ══════════════════════════════════════════════════════════════════════════════
# Email
# ══════════════════════════════════════════════════════════════════════════════

class TestEmail:

    def test_valid_email_stored_lowercase(self) -> None:
        email = Email("User@Example.COM")
        assert email.value == "user@example.com"

    def test_whitespace_stripped(self) -> None:
        email = Email("  alice@example.com  ")
        assert email.value == "alice@example.com"

    def test_domain_property(self) -> None:
        email = Email("user@company.io")
        assert email.domain == "company.io"

    def test_local_part_property(self) -> None:
        email = Email("john.doe+tag@example.com")
        assert email.local_part == "john.doe+tag"

    def test_str_returns_value(self) -> None:
        email = Email("test@test.com")
        assert str(email) == "test@test.com"

    def test_frozen_cannot_mutate(self) -> None:
        email = Email("test@test.com")
        with pytest.raises((AttributeError, TypeError)):
            email.value = "other@other.com"  # type: ignore[misc]

    def test_emails_with_same_address_are_equal(self) -> None:
        assert Email("abc@xyz.com") == Email("ABC@XYZ.COM")

    @pytest.mark.parametrize("bad", [
        "",
        "   ",
        "not-an-email",
        "@no-local.com",
        "no-at-sign",
        "double@@at.com",
        "missing-tld@host",
    ])
    def test_invalid_emails_raise_value_error(self, bad: str) -> None:
        with pytest.raises(ValueError):
            Email(bad)

    @pytest.mark.parametrize("valid", [
        "simple@example.com",
        "user.name+tag@domain.co.uk",
        "user_123@sub.domain.org",
        "x@y.com",
    ])
    def test_valid_emails_accepted(self, valid: str) -> None:
        # Should not raise
        email = Email(valid)
        assert email.value  # not empty


# ══════════════════════════════════════════════════════════════════════════════
# DocumentType
# ══════════════════════════════════════════════════════════════════════════════

class TestDocumentType:

    @pytest.mark.parametrize("extension,expected", [
        (".pdf", DocumentType.PDF),
        (".PDF", DocumentType.PDF),        # case insensitive
        (".docx", DocumentType.DOCX),
        (".doc", DocumentType.DOCX),
        (".pptx", DocumentType.PPTX),
        (".ppt", DocumentType.PPTX),
        (".csv", DocumentType.CSV),
        (".xlsx", DocumentType.XLSX),
        (".xls", DocumentType.XLSX),
        (".txt", DocumentType.TXT),
        (".md", DocumentType.TXT),
        (".png", DocumentType.IMAGE),
        (".jpg", DocumentType.IMAGE),
        (".jpeg", DocumentType.IMAGE),
        (".webp", DocumentType.IMAGE),
        (".gif", DocumentType.IMAGE),
        (".bmp", DocumentType.IMAGE),
        (".tiff", DocumentType.IMAGE),
        (".tif", DocumentType.IMAGE),
        (".exe", DocumentType.UNKNOWN),
        (".mp4", DocumentType.UNKNOWN),
        ("",     DocumentType.UNKNOWN),
    ])
    def test_from_extension_mapping(self, extension: str, expected: DocumentType) -> None:
        assert DocumentType.from_extension(extension) == expected

    def test_text_documents_route_to_rag(self) -> None:
        for dtype in (DocumentType.PDF, DocumentType.DOCX, DocumentType.PPTX,
                      DocumentType.CSV, DocumentType.XLSX, DocumentType.TXT):
            assert dtype.is_text_document is True
            assert dtype.is_image_document is False

    def test_image_routes_to_vlm(self) -> None:
        assert DocumentType.IMAGE.is_text_document is False
        assert DocumentType.IMAGE.is_image_document is True

    def test_unknown_is_not_supported(self) -> None:
        assert DocumentType.UNKNOWN.is_supported is False

    def test_all_text_types_have_loader(self) -> None:
        text_types = [DocumentType.PDF, DocumentType.DOCX, DocumentType.PPTX,
                      DocumentType.CSV, DocumentType.XLSX, DocumentType.TXT]
        for dtype in text_types:
            assert dtype.langchain_loader != "", f"{dtype} should have a loader"

    def test_image_has_no_loader(self) -> None:
        assert DocumentType.IMAGE.langchain_loader == ""

    def test_str_value_matches_enum_name(self) -> None:
        assert DocumentType.PDF.value == "pdf"
        assert DocumentType.IMAGE.value == "image"


# ══════════════════════════════════════════════════════════════════════════════
# DocumentStatus
# ══════════════════════════════════════════════════════════════════════════════

class TestDocumentStatus:

    def test_terminal_states(self) -> None:
        assert DocumentStatus.COMPLETED.is_terminal is True
        assert DocumentStatus.FAILED.is_terminal is True
        assert DocumentStatus.PENDING.is_terminal is False
        assert DocumentStatus.PROCESSING.is_terminal is False

    def test_in_progress_states(self) -> None:
        assert DocumentStatus.PENDING.is_in_progress is True
        assert DocumentStatus.PROCESSING.is_in_progress is True
        assert DocumentStatus.COMPLETED.is_in_progress is False
        assert DocumentStatus.FAILED.is_in_progress is False

    def test_successful_is_only_completed(self) -> None:
        assert DocumentStatus.COMPLETED.is_successful is True
        assert DocumentStatus.FAILED.is_successful is False

    def test_str_values(self) -> None:
        assert DocumentStatus.PENDING.value == "pending"
        assert DocumentStatus.PROCESSING.value == "processing"
        assert DocumentStatus.COMPLETED.value == "completed"
        assert DocumentStatus.FAILED.value == "failed"


# ══════════════════════════════════════════════════════════════════════════════
# MessageRole
# ══════════════════════════════════════════════════════════════════════════════

class TestMessageRole:

    def test_user_is_human(self) -> None:
        assert MessageRole.USER.is_human is True
        assert MessageRole.USER.is_ai is False
        assert MessageRole.USER.is_system is False

    def test_assistant_is_ai(self) -> None:
        assert MessageRole.ASSISTANT.is_ai is True
        assert MessageRole.ASSISTANT.is_human is False
        assert MessageRole.ASSISTANT.is_system is False

    def test_system_is_system(self) -> None:
        assert MessageRole.SYSTEM.is_system is True
        assert MessageRole.SYSTEM.is_human is False
        assert MessageRole.SYSTEM.is_ai is False

    def test_str_values(self) -> None:
        assert MessageRole.USER.value == "user"
        assert MessageRole.ASSISTANT.value == "assistant"
        assert MessageRole.SYSTEM.value == "system"

    def test_json_serialisable(self) -> None:
        import json
        # str enum: use .value for standard JSON serialisation
        assert json.dumps({"role": MessageRole.USER.value}) == '{"role": "user"}'
        # Direct json.dumps works because MessageRole inherits from str
        serialised = json.loads(json.dumps({"role": MessageRole.USER}))
        assert serialised["role"] == "user"
