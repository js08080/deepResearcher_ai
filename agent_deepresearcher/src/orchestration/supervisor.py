"""
Supervisor - Orchestrates multi-agent research workflow.
Routes between agents using LangGraph state machine pattern.
"""

import logging
from typing import List, Dict, Any, Literal

from langgraph.graph import StateGraph, END
from typing import Any
# CompiledGraph symbol location can vary between langgraph versions; avoid
# importing it directly to prevent import-time failures. Use a generic `Any`
# return type for the compiled workflow.

from src.core.types import ResearchState
from src.core.llm_provider import OpenRouterProvider
from src.agents.retriever_agent import RetrieverAgent
from src.agents.analyzer_agent import AnalyzerAgent
from src.agents.insight_agent import InsightAgent
from src.agents.report_agent import ReportAgent

logger = logging.getLogger(__name__)


class ResearchSupervisor:
    """
    Coordinates multi-agent research using LangGraph supervisor pattern.
    Routes execution: Retriever → Analyzer → Insight → Reporter
    """

    def __init__(self, llm_provider: OpenRouterProvider):
        """
        Initialize supervisor with agent instances.

        Args:
            llm_provider: LLM provider for all agents
        """
        self.llm_provider = llm_provider

        # Initialize specialized agents
        self.agents = {
            "retriever": RetrieverAgent(llm_provider),
            "analyzer": AnalyzerAgent(llm_provider),
            "insight": InsightAgent(llm_provider),
            "reporter": ReportAgent(llm_provider),
        }

        # Build the orchestration graph
        self.graph = self._build_graph()

        logger.info("[Supervisor] Initialized with 4 specialized agents")

    def _build_graph(self) -> Any:
        """
        Build LangGraph state machine for research orchestration.

        Flow:
        START → retriever → analyzer → insight → reporter → END
        """
        workflow = StateGraph(ResearchState)

        # Add agent nodes
        workflow.add_node("retriever", self.agents["retriever"].execute)
        workflow.add_node("analyzer", self.agents["analyzer"].execute)
        workflow.add_node("insight", self.agents["insight"].execute)
        workflow.add_node("reporter", self.agents["reporter"].execute)

        # Add supervisor node for routing decisions
        workflow.add_node("supervisor", self._supervision_node)

        # Define edges (linear flow with iteration logic)
        workflow.add_edge("supervisor", "retriever")
        workflow.add_edge("retriever", "analyzer")
        workflow.add_edge("analyzer", "insight")
        workflow.add_edge("insight", "reporter")

        # Conditional edge from reporter back to supervisor for next iteration
        workflow.add_conditional_edges(
            "reporter",
            self._should_continue_research,
            {
                "continue": "supervisor",
                "complete": END,
            },
        )

        # Set entry point
        workflow.set_entry_point("supervisor")

        # Compile graph (returns a runtime-compiled graph object)
        return workflow.compile()

    async def _supervision_node(self, state: ResearchState) -> ResearchState:
        """
        Supervisor node - evaluates research progress and updates iteration.

        Args:
            state: Current research state

        Returns:
            Updated state with iteration counter
        """
        state["current_iteration"] += 1

        logger.info(
            f"[Supervisor] Iteration {state['current_iteration']} "
            f"- {len(state['papers_found'])} papers, "
            f"{len(state['key_findings'])} findings",
            extra={"session_id": state["session_id"]},
        )

        return state

    def _should_continue_research(self, state: ResearchState) -> Literal["continue", "complete"]:
        """
        Decision logic for continuing or ending research.

        Criteria:
        - Max iterations reached → stop
        - Sufficient sources found → stop
        - Otherwise → continue

        Args:
            state: Current research state

        Returns:
            "continue" to loop, "complete" to end
        """
        max_iter = state["max_iterations"]
        current_iter = state["current_iteration"]

        # Stop if max iterations reached
        if current_iter >= max_iter:
            logger.info(f"[Research] Max iterations ({max_iter}) reached")
            return "complete"

        # Stop if enough sources are found
        total_sources = (
            len(state["papers_found"])
            + len(state["news_articles"])
            + len(state["web_sources"])
        )

        if total_sources >= 10 and len(state["key_findings"]) >= 3:
            logger.info(
                f"[Research] Sufficient sources found ({total_sources}), ending research"
            )
            return "complete"

        # Continue for more data
        logger.info(
            f"[Research] Continuing research - iteration {current_iter}/{max_iter}, "
            f"sources: {total_sources}"
        )
        return "continue"

    async def conduct_research(
        self, session_id: str, state: ResearchState
    ) -> ResearchState:
        """
        Run complete research workflow.

        Args:
            session_id: Session identifier
            state: Initial research state

        Returns:
            Final state with all findings and report
        """
        logger.info(
            f"[Research] Starting research session: {session_id}",
            extra={"session_id": session_id},
        )

        try:
            # Run the graph
            final_state = await self.graph.ainvoke(state)

            # Ensure report is marked as complete
            if final_state.get("research_report"):
                final_state["research_report"]["status"] = "completed"

            logger.info(
                f"[Research] Completed with {len(final_state['key_findings'])} findings",
                extra={"session_id": session_id},
            )

            return final_state

        except Exception as e:
            logger.error(
                f"[Research] Failed: {e}",
                exc_info=True,
                extra={"session_id": session_id},
            )
            state["error_messages"].append(str(e))
            return state

    def get_agent_stats(self) -> Dict[str, Any]:
        """
        Get execution statistics for all agents.

        Returns:
            Dict with stats for each agent
        """
        return {
            agent_name: agent.stats for agent_name, agent in self.agents.items()
        }

    def reset_agents(self) -> None:
        """Reset all agent execution counters and stats."""
        for agent in self.agents.values():
            agent.execution_count = 0
            agent.total_duration = 0.0
        logger.info("[Supervisor] Agent stats reset")
