"""
Base agent class for all research agents.
Provides common functionality and interface for LangGraph-based agents.
"""

import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime

from langchain.tools import Tool
from langgraph.graph import StateGraph

from src.core.types import ResearchState, ExecutionStep
from src.core.llm_provider import OpenRouterProvider

logger = logging.getLogger(__name__)


class ResearchAgent(ABC):
    """
    Base class for all research agents.
    Provides common functionality for specialized agents in the research workflow.
    """

    def __init__(
        self,
        name: str,
        llm_provider: OpenRouterProvider,
        tools: Optional[List[Tool]] = None,
        description: str = "",
    ):
        """
        Initialize research agent.

        Args:
            name: Agent name (e.g., "Retriever", "Analyzer")
            llm_provider: LLM provider instance
            tools: List of tools available to this agent
            description: Description of agent's role
        """
        self.name = name
        self.description = description
        self.llm_provider = llm_provider
        self.tools = tools or []
        self.tool_names = [tool.name for tool in self.tools]
        self.execution_count = 0
        self.total_duration = 0.0

    async def execute(self, state: ResearchState) -> ResearchState:
        """
        Execute agent logic on research state.
        Must be implemented by subclasses.

        Args:
            state: Current research state

        Returns:
            Updated research state
        """
        raise NotImplementedError(f"{self.name} must implement execute()")

    async def _log_execution(
        self,
        state: ResearchState,
        action: str,
        tool_used: Optional[str] = None,
        result_summary: str = "",
        status: str = "success",
        error_message: Optional[str] = None,
        duration_seconds: float = 0.0,
    ) -> ResearchState:
        """
        Log agent execution step to trace.

        Args:
            state: Research state
            action: Description of action taken
            tool_used: Name of tool used (if any)
            result_summary: Summary of results
            status: 'success', 'failed', or 'skipped'
            error_message: Error message if failed
            duration_seconds: Execution duration

        Returns:
            Updated state with execution trace
        """
        step: ExecutionStep = {
            "timestamp": datetime.now().isoformat(),
            "agent_name": self.name,
            "action": action,
            "tool_used": tool_used,
            "input_data": {},
            "result_summary": result_summary,
            "status": status,
            "error_message": error_message,
            "duration_seconds": duration_seconds,
        }

        state["execution_trace"].append(step)
        state["current_agent"] = self.name

        logger.info(
            f"[{self.name}] {action} - {status} ({duration_seconds:.2f}s)",
            extra={"session_id": state["session_id"]},
        )

        return state

    def _format_sources_for_context(
        self, sources: Dict[str, Any]
    ) -> str:
        """
        Format sources into readable context for LLM.

        Args:
            sources: Dictionary of source collections

        Returns:
            Formatted string for LLM context
        """
        context = []

        if sources.get("papers"):
            context.append("## Academic Papers")
            for paper in sources["papers"][:5]:  # Limit to 5
                context.append(
                    f"- {paper.get('title', 'N/A')} "
                    f"(arXiv: {paper.get('arxiv_id', 'N/A')})"
                )

        if sources.get("news"):
            context.append("\n## News Articles")
            for article in sources["news"][:5]:
                context.append(
                    f"- {article.get('title', 'N/A')} "
                    f"({article.get('source_name', 'N/A')})"
                )

        if sources.get("web"):
            context.append("\n## Web Sources")
            for result in sources["web"][:5]:
                context.append(
                    f"- {result.get('title', 'N/A')} "
                    f"({result.get('domain', 'N/A')})"
                )

        return "\n".join(context)

    async def call_llm(
        self,
        system_prompt: str,
        user_message: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        tools: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """
        Call LLM with system and user prompts.

        Args:
            system_prompt: System prompt for agent role
            user_message: User message/query
            model: Model to use (defaults to primary)
            temperature: Sampling temperature
            max_tokens: Maximum response tokens
            tools: Optional tool definitions for function calling

        Returns:
            LLM response dict
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        return await self.llm_provider.query(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            tools=tools,
        )

    def _extract_text_response(self, response: Dict[str, Any]) -> str:
        """
        Extract text content from LLM response.

        Args:
            response: LLM response dict

        Returns:
            Text content from first choice
        """
        try:
            if response.get("choices") and len(response["choices"]) > 0:
                choice = response["choices"][0]
                if choice.get("message"):
                    return choice["message"].get("content", "")
        except (KeyError, TypeError, IndexError):
            pass

        return ""

    def _extract_tool_calls(self, response: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract tool calls from LLM response.

        Args:
            response: LLM response dict

        Returns:
            List of tool call dicts with {name, arguments}
        """
        tool_calls = []

        try:
            if response.get("choices") and len(response["choices"]) > 0:
                choice = response["choices"][0]
                if choice.get("message") and choice["message"].get("tool_calls"):
                    tool_calls = choice["message"]["tool_calls"]
        except (KeyError, TypeError, IndexError):
            pass

        return tool_calls

    @property
    def stats(self) -> Dict[str, Any]:
        """Get agent execution statistics."""
        avg_duration = 0.0
        if self.execution_count > 0:
            avg_duration = self.total_duration / self.execution_count

        return {
            "name": self.name,
            "execution_count": self.execution_count,
            "total_duration_seconds": self.total_duration,
            "average_duration_seconds": avg_duration,
        }
