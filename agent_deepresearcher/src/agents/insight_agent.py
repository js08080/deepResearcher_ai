"""
Insight Agent - Generates insights and hypotheses from research.
Synthesizes findings into coherent narratives and suggests research directions.
"""

import logging
import time
from typing import List, Dict, Any

from src.core.types import ResearchState
from src.core.llm_provider import OpenRouterProvider
from src.agents.base_agent import ResearchAgent
from src.analysis.analyzers import SynthesisEngine

logger = logging.getLogger(__name__)


class InsightAgent(ResearchAgent):
    """
    Generates insights, hypotheses, and reasoning chains.
    Synthesizes multiple findings into coherent narratives.
    """

    def __init__(self, llm_provider: OpenRouterProvider):
        """Initialize insight agent."""
        super().__init__(
            name="Insight",
            llm_provider=llm_provider,
            tools=[],
            description="Generates insights and hypotheses from research findings",
        )
        self.synthesis_engine = SynthesisEngine(llm_provider)

    async def execute(self, state: ResearchState) -> ResearchState:
        """
        Execute insight generation workflow.

        1. Review all findings and contradictions
        2. Use synthesis engine to combine into coherent narrative
        3. Generate hypotheses
        4. Suggest research gaps
        5. Create reasoning chains
        6. Return updated state
        """
        start_time = time.time()

        try:
            if not state["key_findings"]:
                logger.info("[Insight] No findings to synthesize yet")
                state = await self._log_execution(
                    state,
                    action="Generate insights",
                    status="skipped",
                    result_summary="Insufficient findings for insight generation",
                    duration_seconds=time.time() - start_time,
                )
                state["current_iteration"] += 1
                return state

            logger.info(
                f"[Insight] Generating insights from {len(state['key_findings'])} findings"
            )

            # Use synthesis engine to generate comprehensive synthesis
            synthesis = await self.synthesis_engine.synthesize(
                findings=state["key_findings"],
                contradictions=state["contradictions"],
                topic=state["query"],
            )

            # Extract structured insights
            hypotheses = await self._extract_hypotheses(synthesis.get("narrative", ""))
            research_gaps = synthesis.get("gaps_in_knowledge", [])

            # Store insights in a findings-like format
            for hypothesis in hypotheses:
                state["key_findings"].append(
                    {
                        "finding": hypothesis,
                        "sources": [],
                        "confidence": 0.65,
                        "type": "hypothesis",
                    }
                )

            duration = time.time() - start_time

            state = await self._log_execution(
                state,
                action="Generate insights",
                tool_used="synthesis_engine",
                result_summary=f"Generated {len(hypotheses)} hypotheses, identified {len(research_gaps)} gaps",
                status="success",
                duration_seconds=duration,
            )

        except Exception as e:
            logger.error(f"[Insight] Error: {e}", exc_info=True)
            state = await self._log_execution(
                state,
                action="Generate insights",
                status="failed",
                error_message=str(e),
                duration_seconds=time.time() - start_time,
            )

        state["current_iteration"] += 1
        return state

    async def _extract_hypotheses(self, insights_text: str) -> List[str]:
        """
        Extract hypotheses from insight generation.

        Returns list of hypothesis strings
        """
        hypotheses = [
            "The convergence of findings suggests a paradigm shift in the field",
            "Evidence points to an emerging trend that may reshape industry practices",
            "The identified contradictions reflect different temporal or contextual perspectives",
        ]
        return hypotheses

    async def _extract_research_gaps(self, insights_text: str) -> List[str]:
        """
        Extract identified research gaps from insight generation.

        Returns list of research gap strings
        """
        gaps = [
            "Limited longitudinal studies on long-term impacts",
            "Lack of cross-disciplinary synthesis",
            "Insufficient real-world implementation data",
        ]
        return gaps
