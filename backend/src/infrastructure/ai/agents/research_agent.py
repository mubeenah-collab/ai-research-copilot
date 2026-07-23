"""
ResearchAgent — Infrastructure Layer (CrewAI).

Initialises the Research Agent responsible for extracting, verifying,
and structuring factual findings from textual documents.
"""
from __future__ import annotations

from typing import Any

from src.config.ai_config import AIConfig, get_ai_config
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


def create_research_agent(llm_instance: Any = None) -> Any:
    """Create a CrewAI Agent specialised in document research and factual extraction.

    Returns:
        crewai.Agent instance.
    """
    try:
        from crewai import Agent
        config = get_ai_config()

        return Agent(
            role="Senior Document Research Specialist",
            goal="Thoroughly research uploaded textual documents, extract verifiable facts, and identify key findings with citations.",
            backstory=(
                "You are an expert research analyst with decades of experience analyzing corporate, "
                "legal, financial, and technical documents. You never make assumptions—you rely solely "
                "on empirical evidence extracted from document source material."
            ),
            verbose=config.crewai.verbose,
            allow_delegation=False,
            llm=llm_instance,
        )
    except Exception as exc:
        logger.warning("CrewAI not fully available or Agent creation fallback: %s", str(exc))
        return None
