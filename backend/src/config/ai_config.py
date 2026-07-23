"""
AI Configuration — Configuration Layer.

Provides typed, immutable configuration objects for all AI components:
  - Gemini LLM (text generation)
  - Gemini Vision (multimodal / image understanding)
  - Gemini Embeddings (vector representation)
  - RAG pipeline parameters
  - CrewAI agent settings

All AI modules import from this module rather than reading settings directly,
ensuring a single point of change for AI parameters.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from src.config.settings import get_settings


# ── Gemini LLM ───────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class GeminiLLMConfig:
    """Configuration for the Gemini text generation model.

    frozen=True ensures config is immutable after construction —
    no AI module can accidentally mutate shared config at runtime.
    """
    api_key: str
    model: str
    temperature: float
    max_output_tokens: int
    top_p: float
    top_k: int


# ── Gemini Vision ─────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class GeminiVisionConfig:
    """Configuration for Gemini multimodal (Vision Language Model)."""
    api_key: str
    model: str
    temperature: float
    max_output_tokens: int


# ── Gemini Embeddings ─────────────────────────────────────────────────────────

@dataclass(frozen=True)
class GeminiEmbeddingConfig:
    """Configuration for the Gemini text embedding model."""
    api_key: str
    model: str
    # Task type hints the embedding model for optimised retrieval
    document_task_type: str = "retrieval_document"
    query_task_type: str = "retrieval_query"


# ── RAG Pipeline ─────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class RAGConfig:
    """Parameters controlling the RAG ingestion and retrieval pipeline."""
    chunk_size: int
    chunk_overlap: int
    max_retrieval_docs: int
    similarity_threshold: float


# ── CrewAI ───────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class CrewAIConfig:
    """Configuration for the CrewAI multi-agent orchestration system."""
    verbose: bool
    max_iterations: int


# ── Aggregate ─────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class AIConfig:
    """Single aggregated AI configuration object.

    Passed into AI module factories to avoid coupling
    infrastructure classes to Pydantic Settings directly.
    """
    llm: GeminiLLMConfig
    vision: GeminiVisionConfig
    embedding: GeminiEmbeddingConfig
    rag: RAGConfig
    crewai: CrewAIConfig


def get_ai_config() -> AIConfig:
    """Build and return an immutable AIConfig from application settings.

    Returns:
        AIConfig frozen dataclass with all sub-configs populated.
    """
    s = get_settings()

    return AIConfig(
        llm=GeminiLLMConfig(
            api_key=s.GOOGLE_API_KEY,
            model=s.GEMINI_LLM_MODEL,
            temperature=s.GEMINI_TEMPERATURE,
            max_output_tokens=s.GEMINI_MAX_OUTPUT_TOKENS,
            top_p=s.GEMINI_TOP_P,
            top_k=s.GEMINI_TOP_K,
        ),
        vision=GeminiVisionConfig(
            api_key=s.GOOGLE_API_KEY,
            model=s.GEMINI_VISION_MODEL,
            temperature=s.GEMINI_TEMPERATURE,
            max_output_tokens=s.GEMINI_MAX_OUTPUT_TOKENS,
        ),
        embedding=GeminiEmbeddingConfig(
            api_key=s.GOOGLE_API_KEY,
            model=s.GEMINI_EMBEDDING_MODEL,
        ),
        rag=RAGConfig(
            chunk_size=s.CHUNK_SIZE,
            chunk_overlap=s.CHUNK_OVERLAP,
            max_retrieval_docs=s.MAX_RETRIEVAL_DOCS,
            similarity_threshold=s.SIMILARITY_THRESHOLD,
        ),
        crewai=CrewAIConfig(
            verbose=s.CREWAI_VERBOSE,
            max_iterations=s.CREWAI_MAX_ITERATIONS,
        ),
    )
