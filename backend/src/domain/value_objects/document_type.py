"""
Document Type & Status Value Objects — Domain Layer.

DocumentType  : Enum of supported file/media types.
DocumentStatus: Enum of document processing pipeline states.

Both use str mixin so instances serialise naturally to/from JSON
and SQLAlchemy string columns without extra conversion.
"""
from __future__ import annotations

from enum import Enum


class DocumentType(str, Enum):
    """Supported document media types.

    Text document types (PDF, DOCX, PPTX, CSV, XLSX, TXT) are routed
    through the RAG pipeline.
    IMAGE type is routed through the VLM (Gemini Vision) pipeline.
    """

    PDF = "pdf"
    DOCX = "docx"
    PPTX = "pptx"
    CSV = "csv"
    XLSX = "xlsx"
    TXT = "txt"
    IMAGE = "image"
    UNKNOWN = "unknown"

    # ── Factory ──────────────────────────────────────────────────────────────

    @classmethod
    def from_extension(cls, extension: str) -> "DocumentType":
        """Map a file extension to the appropriate DocumentType.

        Args:
            extension: File extension including dot (e.g. '.pdf', '.PNG').
                       Case-insensitive.

        Returns:
            Matching DocumentType, or UNKNOWN for unsupported extensions.
        """
        mapping: dict[str, DocumentType] = {
            ".pdf": cls.PDF,
            ".docx": cls.DOCX,
            ".doc": cls.DOCX,
            ".pptx": cls.PPTX,
            ".ppt": cls.PPTX,
            ".csv": cls.CSV,
            ".xlsx": cls.XLSX,
            ".xls": cls.XLSX,
            ".txt": cls.TXT,
            ".md": cls.TXT,
            ".png": cls.IMAGE,
            ".jpg": cls.IMAGE,
            ".jpeg": cls.IMAGE,
            ".webp": cls.IMAGE,
            ".gif": cls.IMAGE,
            ".bmp": cls.IMAGE,
            ".tiff": cls.IMAGE,
            ".tif": cls.IMAGE,
        }
        return mapping.get(extension.strip().lower(), cls.UNKNOWN)

    # ── Derived properties ───────────────────────────────────────────────────

    @property
    def is_text_document(self) -> bool:
        """True if this type is processed through the RAG text pipeline."""
        return self in (
            DocumentType.PDF,
            DocumentType.DOCX,
            DocumentType.PPTX,
            DocumentType.CSV,
            DocumentType.XLSX,
            DocumentType.TXT,
        )

    @property
    def is_image_document(self) -> bool:
        """True if this type is processed through the VLM vision pipeline."""
        return self == DocumentType.IMAGE

    @property
    def is_supported(self) -> bool:
        """True if this type has a processing pipeline (not UNKNOWN)."""
        return self != DocumentType.UNKNOWN

    @property
    def langchain_loader(self) -> str:
        """Return the LangChain document loader identifier for this type.

        Used by the document_loader.py to select the correct loader class.
        """
        _loader_map: dict[DocumentType, str] = {
            DocumentType.PDF: "PyPDFLoader",
            DocumentType.DOCX: "Docx2txtLoader",
            DocumentType.PPTX: "UnstructuredPowerPointLoader",
            DocumentType.CSV: "CSVLoader",
            DocumentType.XLSX: "PandasExcelLoader",
            DocumentType.TXT: "TextLoader",
        }
        return _loader_map.get(self, "")


class DocumentStatus(str, Enum):
    """Processing pipeline state for a Document.

    State machine transitions:
        PENDING → PROCESSING → COMPLETED
                             ↘ FAILED

    Any state can transition to FAILED (network error, OCR failure, etc.)
    """

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

    # ── Derived properties ───────────────────────────────────────────────────

    @property
    def is_terminal(self) -> bool:
        """True for end states that cannot transition further (COMPLETED, FAILED)."""
        return self in (DocumentStatus.COMPLETED, DocumentStatus.FAILED)

    @property
    def is_in_progress(self) -> bool:
        """True for states where processing is still possible."""
        return self in (DocumentStatus.PENDING, DocumentStatus.PROCESSING)

    @property
    def is_successful(self) -> bool:
        """True only for COMPLETED."""
        return self == DocumentStatus.COMPLETED
