"""
ReportCrewOrchestrator — Infrastructure Layer (CrewAI).

Orchestrates multi-agent research and synthesis tasks:
  1. Research Task  (Research Agent) — extracts factual context from document passages.
  2. Vision Task    (Vision Agent)   — analyzes diagrams, charts, and image descriptions.
  3. Synthesis Task (Synthesis Agent)— merges outputs into a structured Markdown Report.

Includes graceful fallback to ILLMService direct prompt generation if CrewAI environment fails.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.domain.services.i_llm_service import ILLMService
from src.infrastructure.ai.agents.research_agent import create_research_agent
from src.infrastructure.ai.agents.synthesis_agent import create_synthesis_agent
from src.infrastructure.ai.agents.vision_agent import create_vision_agent
from src.infrastructure.ai.prompts.prompt_registry import (
    REPORT_SYSTEM_PROMPT,
    PromptRegistry,
)
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


@dataclass(frozen=True)
class SynthesizedReportOutput:
    """Output payload from CrewAI multi-agent report synthesis."""
    title: str
    content: str
    summary: str


class ReportCrewOrchestrator:
    """Multi-Agent CrewAI Orchestrator for Report Generation."""

    def __init__(self, llm_service: ILLMService) -> None:
        self._llm = llm_service

    async def generate_report(
        self,
        topic_or_title: str,
        context_passages: list[str],
        visual_descriptions: list[str] | None = None,
    ) -> SynthesizedReportOutput:
        """Run multi-agent synthesis or fallback to LLM generation.

        Args:
            topic_or_title:     Report title or focus topic.
            context_passages:   Retrieved text document passages.
            visual_descriptions: Optional text descriptions of image assets.

        Returns:
            SynthesizedReportOutput with Markdown title, content, and executive summary.
        """
        logger.info("Starting report generation for topic: %s", topic_or_title)

        text_context = "\n\n".join(context_passages) if context_passages else "No textual passages provided."
        vision_context = "\n\n".join(visual_descriptions) if visual_descriptions else "No visual assets attached."

        # Attempt CrewAI multi-agent orchestration
        try:
            from crewai import Crew, Process, Task

            research_agent = create_research_agent()
            vision_agent = create_vision_agent()
            synthesis_agent = create_synthesis_agent()

            if research_agent and vision_agent and synthesis_agent:
                task1 = Task(
                    description=f"Analyze the following document passages regarding '{topic_or_title}' and extract key data points:\n{text_context[:2000]}",
                    expected_output="A structured list of verified facts, statistics, and findings.",
                    agent=research_agent,
                )

                task2 = Task(
                    description=f"Analyze the visual asset descriptions for '{topic_or_title}':\n{vision_context[:2000]}",
                    expected_output="Detailed visual observations, chart data, and diagram workflows.",
                    agent=vision_agent,
                )

                task3 = Task(
                    description=f"Synthesize the research findings and visual observations into a complete Markdown report titled '{topic_or_title}'. Include an Executive Summary section.",
                    expected_output="A complete Markdown document starting with an Executive Summary followed by thematic sections.",
                    agent=synthesis_agent,
                )

                crew = Crew(
                    agents=[research_agent, vision_agent, synthesis_agent],
                    tasks=[task1, task2, task3],
                    process=Process.sequential,
                    verbose=False,
                )

                result = crew.kickoff()
                report_md = str(result)

                summary = self._extract_summary(report_md)
                return SynthesizedReportOutput(
                    title=topic_or_title,
                    content=report_md,
                    summary=summary,
                )
        except Exception as exc:
            logger.info("CrewAI execution fallback to ILLMService: %s", str(exc))

        # Fallback: direct ILLMService synthesis
        return await self._fallback_llm_synthesis(topic_or_title, text_context, vision_context)

    async def _fallback_llm_synthesis(
        self,
        title: str,
        text_context: str,
        vision_context: str,
    ) -> SynthesizedReportOutput:
        """Direct synthesis using ILLMService."""
        prompt = (
            f"Report Title: {title}\n\n"
            f"Document Findings:\n{text_context}\n\n"
            f"Visual Asset Analysis:\n{vision_context}\n\n"
            "Generate a complete, publication-grade Markdown research report. "
            "Start with an '## Executive Summary' section."
        )

        content = await self._llm.generate(
            prompt=prompt,
            system_prompt=REPORT_SYSTEM_PROMPT,
        )

        summary = self._extract_summary(content)
        return SynthesizedReportOutput(
            title=title,
            content=content,
            summary=summary,
        )

    @staticmethod
    def _extract_summary(markdown_text: str) -> str:
        """Extract executive summary portion from Markdown text."""
        lines = markdown_text.split("\n")
        summary_lines = []
        capturing = False

        for line in lines:
            if "executive summary" in line.lower() or "summary" in line.lower():
                capturing = True
                continue
            if capturing:
                if line.startswith("##") or line.startswith("# "):
                    break
                if line.strip():
                    summary_lines.append(line.strip())

        if summary_lines:
            return " ".join(summary_lines[:5])
        return markdown_text[:300] + "..." if len(markdown_text) > 300 else markdown_text
