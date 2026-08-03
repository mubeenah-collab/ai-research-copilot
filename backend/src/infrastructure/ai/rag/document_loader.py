"""
DocumentLoader — Infrastructure Layer.

Extracts text content and metadata from supported document files:
  - PDF  (.pdf via pypdf)
  - DOCX (.docx via python-docx)
  - PPTX (.pptx via python-pptx)
  - CSV  (.csv via pandas)
  - XLSX (.xlsx via openpyxl / pandas)
  - TXT  (.txt, .md plain text)

Returns a list of dict items containing {'content': str, 'metadata': dict}.
"""
from __future__ import annotations

import csv
import os
from dataclasses import dataclass
from typing import Any

from src.domain.errors.validation_error import DomainValidationError
from src.domain.value_objects.document_type import DocumentType
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


@dataclass(frozen=True)
class LoadedPage:
    """Extracted text page or section with page metadata."""
    content: str
    page_number: int | None = None
    metadata: dict[str, Any] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.metadata is None:
            object.__setattr__(self, "metadata", {})


class DocumentLoader:
    """Unified document file text loader."""

    @staticmethod
    def _sanitize_text(text: str) -> str:
        """Remove null bytes and other characters illegal in PostgreSQL UTF-8.

        pypdf can embed NUL (0x00) bytes from raw PDF streams; PostgreSQL's
        VARCHAR / TEXT columns reject any 0x00 byte with
        CharacterNotInRepertoireError.  We also strip other C0/C1 control
        characters that are legal in Python strings but problematic in the DB,
        while preserving normal whitespace (\t, \n, \r).
        """
        # Strip NUL bytes (most common culprit from pypdf)
        text = text.replace("\x00", "")
        # Strip remaining non-printable control characters except tab/newline/CR
        text = "".join(
            ch for ch in text
            if ch in ("\t", "\n", "\r") or (ord(ch) >= 32 and ord(ch) != 127)
        )
        return text

    @staticmethod
    def load(file_path: str, doc_type: DocumentType | None = None) -> list[LoadedPage]:
        """Load text pages from a file.

        Args:
            file_path: Absolute or relative file path.
            doc_type:  Optional DocumentType. Inferred from extension if None.

        Returns:
            List of LoadedPage objects containing extracted text and page numbers.
        """
        if not os.path.exists(file_path):
            raise DomainValidationError(f"File not found: {file_path}")

        if doc_type is None:
            ext = os.path.splitext(file_path)[1]
            doc_type = DocumentType.from_extension(ext)

        if doc_type == DocumentType.PDF:
            return DocumentLoader._load_pdf(file_path)
        elif doc_type == DocumentType.DOCX:
            return DocumentLoader._load_docx(file_path)
        elif doc_type == DocumentType.PPTX:
            return DocumentLoader._load_pptx(file_path)
        elif doc_type == DocumentType.CSV:
            return DocumentLoader._load_csv(file_path)
        elif doc_type == DocumentType.XLSX:
            return DocumentLoader._load_excel(file_path)
        elif doc_type == DocumentType.TXT:
            return DocumentLoader._load_text(file_path)
        else:
            raise DomainValidationError(
                f"Document type '{doc_type}' is not supported by DocumentLoader."
            )

    @staticmethod
    def _load_pdf(file_path: str) -> list[LoadedPage]:
        """Extract pages from PDF file using pypdf."""
        pages: list[LoadedPage] = []
        try:
            import pypdf
            reader = pypdf.PdfReader(file_path)
            for i, page in enumerate(reader.pages, 1):
                text = DocumentLoader._sanitize_text(page.extract_text() or "")
                if text.strip():
                    pages.append(LoadedPage(content=text.strip(), page_number=i))
        except Exception as exc:
            logger.error("Failed to extract PDF %s: %s", file_path, str(exc))
            raise DomainValidationError(f"Could not read PDF file: {exc}") from exc

        return pages if pages else [LoadedPage(content="[Empty PDF document]")]

    @staticmethod
    def _load_docx(file_path: str) -> list[LoadedPage]:
        """Extract paragraphs from DOCX file using python-docx."""
        try:
            import docx
            doc = docx.Document(file_path)
            paragraphs = [
                DocumentLoader._sanitize_text(p.text).strip()
                for p in doc.paragraphs
                if p.text.strip()
            ]
            full_text = "\n\n".join(paragraphs)
            return [LoadedPage(content=full_text or "[Empty DOCX document]")]
        except Exception as exc:
            logger.error("Failed to extract DOCX %s: %s", file_path, str(exc))
            raise DomainValidationError(f"Could not read DOCX file: {exc}") from exc

    @staticmethod
    def _load_pptx(file_path: str) -> list[LoadedPage]:
        """Extract slide text from PPTX file using python-pptx."""
        pages: list[LoadedPage] = []
        try:
            import pptx
            prs = pptx.Presentation(file_path)
            for i, slide in enumerate(prs.slides, 1):
                text_runs = []
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        text_runs.append(
                            DocumentLoader._sanitize_text(shape.text).strip()
                        )
                slide_text = "\n".join(text_runs)
                if slide_text.strip():
                    pages.append(LoadedPage(content=slide_text, page_number=i))
        except Exception as exc:
            logger.error("Failed to extract PPTX %s: %s", file_path, str(exc))
            raise DomainValidationError(f"Could not read PPTX file: {exc}") from exc

        return pages if pages else [LoadedPage(content="[Empty PPTX document]")]

    @staticmethod
    def _load_csv(file_path: str) -> list[LoadedPage]:
        """Extract rows from CSV file as plain text table."""
        try:
            import pandas as pd
            df = pd.read_csv(file_path)
            csv_text = df.to_string(index=False)
            return [LoadedPage(content=csv_text or "[Empty CSV document]")]
        except Exception as exc:
            logger.error("Failed to extract CSV %s: %s", file_path, str(exc))
            raise DomainValidationError(f"Could not read CSV file: {exc}") from exc

    @staticmethod
    def _load_excel(file_path: str) -> list[LoadedPage]:
        """Extract sheets from Excel file using pandas."""
        pages: list[LoadedPage] = []
        try:
            import pandas as pd
            excel_file = pd.ExcelFile(file_path)
            for i, sheet_name in enumerate(excel_file.sheet_names, 1):
                df = pd.read_excel(excel_file, sheet_name=sheet_name)
                text = f"Sheet: {sheet_name}\n" + df.to_string(index=False)
                pages.append(LoadedPage(content=text, page_number=i, metadata={"sheet": sheet_name}))
        except Exception as exc:
            logger.error("Failed to extract Excel %s: %s", file_path, str(exc))
            raise DomainValidationError(f"Could not read Excel file: {exc}") from exc

        return pages if pages else [LoadedPage(content="[Empty Excel document]")]

    @staticmethod
    def _load_text(file_path: str) -> list[LoadedPage]:
        """Read plain text or markdown file."""
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read().strip()
            return [LoadedPage(content=content or "[Empty text document]")]
        except Exception as exc:
            logger.error("Failed to read text file %s: %s", file_path, str(exc))
            raise DomainValidationError(f"Could not read text file: {exc}") from exc
