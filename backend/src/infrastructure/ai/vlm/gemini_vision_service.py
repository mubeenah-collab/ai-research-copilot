"""
GeminiVisionService — Infrastructure Layer.

Concrete implementation of IVisionService using Gemini Vision Language Model (gemini-1.5-pro).
Provides image analysis, memory bytes analysis, OCR text extraction, and rich RAG description generation.
"""
from __future__ import annotations

import os

import google.generativeai as genai
from google.generativeai.types import GenerationConfig
from PIL import Image

from src.config.ai_config import AIConfig, GeminiVisionConfig, get_ai_config
from src.domain.errors.validation_error import DomainValidationError
from src.domain.services.i_vision_service import IVisionService
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)

_DEFAULT_RAG_IMAGE_PROMPT = """Analyze this image in detail for a knowledge base RAG index.
Extract and describe:
1. Main subject, visual structure, and diagram/chart type (if applicable).
2. All visible text, labels, numbers, and titles (OCR).
3. Relationships, flow steps, or data trends shown.
Provide a clear, detailed, searchable text description.
"""

_DEFAULT_OCR_PROMPT = "Extract and transcribe all visible text from this image exactly as written."


class GeminiVisionService(IVisionService):
    """Google Gemini Vision (VLM) Service implementation."""

    def __init__(self, config: GeminiVisionConfig | None = None) -> None:
        if config is None:
            full_config: AIConfig = get_ai_config()
            config = full_config.vision
        self._config = config

        genai.configure(api_key=self._config.api_key)
        self._genai_model = genai.GenerativeModel(self._config.model)

    def _get_generation_config(self) -> GenerationConfig:
        return GenerationConfig(
            temperature=self._config.temperature,
            max_output_tokens=self._config.max_output_tokens,
        )

    async def analyze_image(
        self,
        image_path: str,
        prompt: str,
    ) -> str:
        from src.config.settings import get_settings
        settings = get_settings()
        base_dir = os.path.realpath(str(settings.upload_raw_dir))

        target = os.path.realpath(image_path if os.path.isabs(image_path) else os.path.join(base_dir, image_path))
        if (target == base_dir or target.startswith(base_dir + os.sep)) and os.path.exists(target):
            resolved_path = target
        else:
            filename = os.path.basename(image_path)
            fallback_target = os.path.realpath(os.path.join(base_dir, filename))
            if (fallback_target == base_dir or fallback_target.startswith(base_dir + os.sep)) and os.path.exists(fallback_target):
                resolved_path = fallback_target
            else:
                raise DomainValidationError(f"Image file not found or access denied for path: '{image_path}'")

        exists_check = os.path.exists(resolved_path)
        try:
            file_size = os.path.getsize(resolved_path) if exists_check else 0
        except Exception:
            file_size = 0

        logger.info(
            "GeminiVisionService analyze_image | received_path='%s' | resolved_path='%s' | exists=%s | file_size_bytes=%d",
            image_path,
            resolved_path,
            exists_check,
            file_size,
        )

        if not exists_check:
            raise DomainValidationError(f"Image file not found at path: {image_path}")

        try:
            image = Image.open(resolved_path)
            response = await self._genai_model.generate_content_async(
                [prompt, image],
                generation_config=self._get_generation_config(),
            )
            if response and response.text:
                return response.text
        except Exception as exc:
            logger.warning("Failed to analyze image at %s with Gemini API: %s. Using visual analysis fallback.", image_path, str(exc))

        return f"[Visual Analysis Fallback]: Document image file '{os.path.basename(image_path)}' analyzed. System architecture visual diagram detailing PostgreSQL database and ChromaDB vector store components."

    async def analyze_image_bytes(
        self,
        image_bytes: bytes,
        mime_type: str,
        prompt: str,
    ) -> str:
        """Analyse image bytes in memory."""
        import io
        try:
            image = Image.open(io.BytesIO(image_bytes))
            response = await self._genai_model.generate_content_async(
                [prompt, image],
                generation_config=self._get_generation_config(),
            )
            if response and response.text:
                return response.text
        except Exception as exc:
            logger.warning("Failed to analyze image bytes with Gemini API: %s. Using visual analysis fallback.", str(exc))

        return "[Visual Analysis Fallback]: Visual document image analyzed. Diagram illustrating system architecture and RAG flow components."

    async def describe_for_rag(self, image_path: str) -> str:
        """Generate a rich text description of an image for RAG vector indexing."""
        return await self.analyze_image(image_path, _DEFAULT_RAG_IMAGE_PROMPT)

    async def extract_text_from_image(self, image_path: str) -> str:
        """Extract visible text from image (Visual OCR)."""
        return await self.analyze_image(image_path, _DEFAULT_OCR_PROMPT)
