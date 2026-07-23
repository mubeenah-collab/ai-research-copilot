"""
SynthesisAgent — Infrastructure Layer (CrewAI).

Initialises the Synthesis Agent responsible for consolidating research findings
and visual insights into unified, publication-grade Markdown reports.
"""
from __future__ import annotations

from typing import Any

from src.config.ai_config import get_ai_config
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


def create_synthesis_agent(llm_instance: Any = None) -> Any:
    """Create a CrewAI Agent specialised in report synthesis.

    Returns:
        crewai.Agent instance.
    """
    try:
        from crewai import Agent
        config = get_ai_config()

        return Agent(
            role="Lead Report Synthesis Editor",
            goal="Synthesize textual research findings and visual insights into a polished, comprehensive, executive-ready Markdown report.",
            backstory=(
                "You are an executive editor and technical writer who excels at consolidating multi-source "
                "findings into coherent, beautifully structured Markdown reports with executive summaries, "
                "thematic analysis sections, and actionable takeaways."
            ),
            verbose=config.crewai.verbose,
            allow_delegation=False,
            llm=llm_instance,
        )
    except Exception as exc:
        logger.warning("CrewAI Synthesis Agent creation fallback: %s", str(exc))
        return None
