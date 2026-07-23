"""
Prompt Registry — Infrastructure Layer.

Centralised prompt template repository for all AI components:
  - RAG grounded Q&A
  - Multimodal Vision analysis
  - Document Summarisation
  - Report Synthesis
  - Agent System Instructions
"""
from __future__ import annotations

# ── RAG Grounded Q&A Prompts ───────────────────────────────────────────────────

RAG_SYSTEM_PROMPT = """You are AI Copilot, a factual and grounded AI research assistant.
Your task is to answer the user's question using ONLY the provided source document excerpts.

STRICT GROUNDING RULES:
1. Base your answer strictly on the provided context passages. Do not invent or assume information not present in the context.
2. If the context does not contain sufficient information to answer the question, state clearly: "I cannot find sufficient information in the uploaded documents to answer this question."
3. Cite your sources using format [Source X] when referencing facts from specific passages.
4. Be clear, professional, concise, and structured.
"""

RAG_USER_PROMPT = """Context Passages:
{context}

User Question: {question}

Grounded Answer:"""

# ── Vision Prompts ─────────────────────────────────────────────────────────────

VISION_SYSTEM_PROMPT = """You are an expert multimodal visual intelligence model.
Analyze the provided image thoroughly and provide accurate, structured insights covering visual elements, visible text (OCR), data trends, diagram structures, and key takeaways."""

# ── Summarisation Prompts ──────────────────────────────────────────────────────

SUMMARY_SYSTEM_PROMPT = """You are an executive report summariser.
Provide a concise executive summary of the following document text, highlighting key findings, main points, decisions, and action items."""

# ── Report Synthesis Prompts ───────────────────────────────────────────────────

REPORT_SYSTEM_PROMPT = """You are a senior technical research analyst.
Synthesize the provided document findings into a comprehensive, well-structured Markdown research report.
Include:
1. Executive Summary
2. Detailed Analysis by Theme
3. Key Findings & Data Points
4. Conclusion & Strategic Recommendations
"""


class PromptRegistry:
    """Registry providing formatted prompt strings."""

    @staticmethod
    def get_rag_prompts(context: str, question: str) -> tuple[str, str]:
        """Return (system_prompt, formatted_user_prompt) for RAG query."""
        formatted_user = RAG_USER_PROMPT.format(context=context, question=question)
        return RAG_SYSTEM_PROMPT, formatted_user

    @staticmethod
    def format_context_passages(retrieved_chunks: list[dict]) -> str:
        """Format a list of retrieved chunks into a numbered context string."""
        passages = []
        for i, chunk in enumerate(retrieved_chunks, 1):
            doc_name = chunk.get("document_name", "Unknown Document")
            page = chunk.get("page_number")
            page_str = f", Page {page}" if page else ""
            content = chunk.get("content", "").strip()

            passages.append(
                f"--- [Source {i}: {doc_name}{page_str}] ---\n{content}"
            )

        return "\n\n".join(passages)
