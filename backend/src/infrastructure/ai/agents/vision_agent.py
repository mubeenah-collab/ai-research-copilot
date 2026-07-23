"""
VisionAgent — Infrastructure Layer (CrewAI).

Initialises the Vision Agent responsible for interpreting charts, technical diagrams,
flowcharts, and screenshots using visual understanding.
"""
from __future__ import annotations

from typing import Any

from src.config.ai_config import get_ai_config
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


def create_vision_agent(llm_instance: Any = None) -> Any:
    """Create a CrewAI Agent specialised in multimodal visual analysis.

    Returns:
        crewai.Agent instance.
    """
    try:
        from crewai import Agent
        config = get_ai_config()

        return Agent(
            role="Multimodal Visual Analyst",
            goal="Interpret visual assets, technical figures, architectural diagrams, flowcharts, and data charts to derive meaningful structured findings.",
            backstory=(
                "You are a multimodal AI vision specialist trained to inspect engineering schematics, "
                "data visualisations, flow diagrams, and user interface screenshots. You translate complex "
                "visual representations into clear text explanations and structured observations."
            ),
            verbose=config.crewai.verbose,
            allow_delegation=False,
            llm=llm_instance,
        )
    except Exception as exc:
        logger.warning("CrewAI Agent creation fallback: %s", str(exc))
        return None
