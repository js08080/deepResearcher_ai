"""
Core type definitions for the research system.
"""

from typing import TypedDict, Annotated, List, Dict, Any, Optional
from datetime import datetime

# langchain_core may not be present in all environments or versions; provide
# graceful fallbacks so the application can start and the typing remains
# informative. Prefer actual langchain_core types when available.
try:
    from langchain_core.messages import BaseMessage, add_messages  # type: ignore
except Exception:
    try:
        # langgraph provides a compatible `add_messages` helper in some setups
        from langgraph.graph import add_messages  # type: ignore
        from typing import Any as BaseMessage  # type: ignore
    except Exception:
        # Last-resort fallbacks: minimal no-op implementations for typing/runtime
        from typing import Any as BaseMessage

        def add_messages(*args, **kwargs):
            """No-op fallback used only for typing metadata when neither
            `langchain_core` nor `langgraph` are available. Returns an identity
            decorator that leaves the annotated object unchanged.
            """

            def _identity(x):
                return x

            return _identity


class PaperMetadata(TypedDict, total=False):
    """Academic paper metadata."""
    arxiv_id: str
    doi: str
    title: str
    authors: List[str]
    published_date: str
    abstract: str
    url: str
    pdf_url: str
    citations_count: Optional[int]
    relevance_score: float
    retrieved_at: str


class NewsArticle(TypedDict, total=False):
    """News article metadata."""
    source_name: str
    title: str
    description: str
    url: str
    published_at: str
    content: str
    credibility_score: float
    retrieved_at: str


class WebSource(TypedDict, total=False):
    """Web search result metadata."""
    title: str
    url: str
    snippet: str
    domain: str
    domain_authority: Optional[float]
    relevance_score: float
    retrieved_at: str


class ExecutionStep(TypedDict, total=False):
    """Single step in agent execution trace."""
    timestamp: str
    agent_name: str
    action: str
    tool_used: Optional[str]
    input_data: Dict[str, Any]
    result_summary: str
    status: str  # "success", "failed", "skipped"
    error_message: Optional[str]
    duration_seconds: float


class ResearchState(TypedDict):
    """
    Complete state for a research operation.
    Follows LangGraph's StateGraph typing conventions.
    """
    # Input/Output
    query: str
    research_report: Optional[Dict[str, Any]]

    # Message history (using LangChain's add_messages for state mutations)
    messages: Annotated[List[BaseMessage], add_messages]

    # Research data collected
    papers_found: List[PaperMetadata]
    news_articles: List[NewsArticle]
    web_sources: List[WebSource]

    # Analysis results
    key_findings: List[Dict[str, Any]]  # {"finding": str, "sources": [], "confidence": float}
    contradictions: List[Dict[str, Any]]  # {"topic": str, "claim_a": str, "claim_b": str, "sources": []}

    # Execution tracking
    current_agent: str
    execution_trace: List[ExecutionStep]
    verified_sources: List[str]
    research_depth: str  # "shallow" or "deep"

    # Metadata
    session_id: str
    start_time: Optional[datetime]
    max_iterations: int
    current_iteration: int
    error_messages: List[str]
