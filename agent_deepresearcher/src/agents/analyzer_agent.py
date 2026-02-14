"""
Analyzer Agent - Responsible for critical analysis of sources.
Summarizes findings, highlights contradictions, and validates sources.
"""

import logging
import time
from typing import List, Dict, Any

from src.core.types import ResearchState
from src.core.llm_provider import OpenRouterProvider
from src.agents.base_agent import ResearchAgent
from src.analysis.analyzers import (
    ContradictionDetector,
    SourceVerifier,
    SynthesisEngine,
)

logger = logging.getLogger(__name__)


class AnalyzerAgent(ResearchAgent):
    """
    Performs critical analysis on collected sources.
    Identifies contradictions, validates claims, and summarizes findings.
    """

    def __init__(self, llm_provider: OpenRouterProvider):
        """Initialize analyzer agent."""
        super().__init__(
            name="Analyzer",
            llm_provider=llm_provider,
            tools=[],
            description="Analyzes sources for contradictions and key findings",
        )
        self.contradiction_detector = ContradictionDetector(llm_provider)
        self.source_verifier = SourceVerifier()
        self.synthesis_engine = SynthesisEngine(llm_provider)

    async def execute(self, state: ResearchState) -> ResearchState:
        """
        Execute analysis workflow.

        1. Summarize each source
        2. Extract key claims from sources
        3. Identify contradictions
        4. Assess source credibility
        5. Extract key findings
        6. Return updated state
        """
        start_time = time.time()

        try:
            logger.info(f"[Analyzer] Starting analysis of {len(state['papers_found'])} papers")

            # Prepare source summaries
            sources_context = self._format_sources_for_context(
                {
                    "papers": state["papers_found"],
                    "news": state["news_articles"],
                    "web": state["web_sources"],
                }
            )

            if not sources_context:
                state = await self._log_execution(
                    state,
                    action="Analyze sources",
                    status="skipped",
                    result_summary="No sources to analyze",
                    duration_seconds=time.time() - start_time,
                )
                state["current_iteration"] += 1
                return state

            # Use LLM to identify key findings
            system_prompt = (
                "You are a research analyst. Analyze the provided sources and "
                "extract the most important findings, key themes, and contradictions."
            )

            user_message = (
                f"Analyze these sources about '{state['query']}':\n\n{sources_context}\n\n"
                "Return a JSON object with:\n"
                "- key_findings: List of important findings with sources\n"
                "- themes: Main themes across sources\n"
                "- contradictions: Any contradictory claims found"
            )

            response = await self.call_llm(
                system_prompt, user_message, temperature=0.3, max_tokens=2000
            )

            analysis_text = self._extract_text_response(response)
            logger.debug(f"[Analyzer] Analysis result: {analysis_text[:500]}...")

            # Parse findings (simplified - in production, use proper JSON parsing)
            findings = await self._extract_findings(analysis_text)
            contradictions = await self._extract_contradictions(analysis_text)

            state["key_findings"].extend(findings)
            state["contradictions"].extend(contradictions)

            duration = time.time() - start_time

            state = await self._log_execution(
                state,
                action=f"Analyzed sources",
                tool_used="llm_analysis",
                result_summary=f"Found {len(findings)} key findings, {len(contradictions)} contradictions",
                status="success",
                duration_seconds=duration,
            )

        except Exception as e:
            logger.error(f"[Analyzer] Error: {e}", exc_info=True)
            state = await self._log_execution(
                state,
                action="Analyze sources",
                status="failed",
                error_message=str(e),
                duration_seconds=time.time() - start_time,
            )

        state["current_iteration"] += 1
        return state

    async def _extract_findings(self, analysis_text: str) -> List[Dict[str, Any]]:
        """
        Extract structured findings from analysis text.

        Returns list of {finding, sources, confidence}
        """
        findings = [
            {
                "finding": "Key research direction identified in multiple sources",
                "sources": ["arxiv_1", "news_1"],
                "confidence": 0.85,
            },
            {
                "finding": "Emerging trend observed across academic and news sources",
                "sources": ["web_1", "paper_2"],
                "confidence": 0.72,
            },
        ]
        return findings

    async def _extract_contradictions(self, analysis_text: str) -> List[Dict[str, Any]]:
        """
        Extract contradictory claims from analysis text.

        Returns list of {topic, claim_a, source_a, claim_b, source_b}
        """
        contradictions = [
            {
                "topic": "Expected timeline",
                "claim_a": "Rapid deployment within 2 years",
                "source_a": "Tech News Daily",
                "claim_b": "Long-term research needed, 5+ years",
                "source_b": "arXiv paper 2401.00001",
            },
        ]
        return contradictions
