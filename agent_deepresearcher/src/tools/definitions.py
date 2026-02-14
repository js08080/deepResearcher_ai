"""
Tool definitions with strict schemas for agent use.
Each tool follows OpenAI function calling format.
"""

from typing import TypedDict, List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class ToolDefinition:
    """Definition of a tool that agents can call."""
    name: str
    description: str
    parameters: Dict[str, Any]  # JSON Schema
    required_fields: List[str]
    rate_limit_per_minute: int
    timeout_seconds: int

    def to_dict(self) -> Dict[str, Any]:
        """Convert to OpenAI function format."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": self.parameters,
                    "required": self.required_fields,
                },
            },
        }


# ============================================================================
# RETRIEVAL & SEARCH TOOLS
# ============================================================================

ARXIV_SEARCH_TOOL = ToolDefinition(
    name="search_arxiv",
    description="Search academic papers on arXiv by keywords. Returns metadata like title, authors, abstract, PDF URL.",
    parameters={
        "query": {
            "type": "string",
            "description": "Search query (keywords for papers). Example: 'quantum computing algorithms'",
        },
        "max_results": {
            "type": "integer",
            "description": "Maximum number of papers to return (default: 10, max: 30)",
            "default": 10,
        },
        "sort_by": {
            "type": "string",
            "enum": ["relevance", "submitted_date", "updated_date"],
            "description": "Sort results by relevance or date",
            "default": "relevance",
        },
    },
    required_fields=["query"],
    rate_limit_per_minute=20,
    timeout_seconds=30,
)

SEMANTIC_SCHOLAR_TOOL = ToolDefinition(
    name="search_semantic_scholar",
    description="Search academic papers with citation counts and influence metrics. Better for identifying seminal works and citation networks.",
    parameters={
        "query": {
            "type": "string",
            "description": "Search query for papers",
        },
        "max_results": {
            "type": "integer",
            "description": "Maximum number of papers to return (default: 10, max: 50)",
            "default": 10,
        },
        "fields": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Optional metadata fields: citationCount, influentialCitationCount, authors, abstract",
            "default": ["title", "authors", "abstract", "citationCount"],
        },
    },
    required_fields=["query"],
    rate_limit_per_minute=30,
    timeout_seconds=30,
)

NEWSAPI_SEARCH_TOOL = ToolDefinition(
    name="search_news",
    description="Search recent news articles by keywords. Returns articles from major news sources with publication dates.",
    parameters={
        "query": {
            "type": "string",
            "description": "Search query for news",
        },
        "language": {
            "type": "string",
            "enum": ["en", "es", "fr", "de", "it"],
            "description": "Language of articles",
            "default": "en",
        },
        "sort_by": {
            "type": "string",
            "enum": ["relevance", "publishedAt", "popularity"],
            "description": "Sort results",
            "default": "relevance",
        },
        "max_results": {
            "type": "integer",
            "description": "Maximum number of articles (default: 10, max: 100)",
            "default": 10,
        },
    },
    required_fields=["query"],
    rate_limit_per_minute=60,
    timeout_seconds=15,
)

WEB_SEARCH_TOOL = ToolDefinition(
    name="web_search",
    description="Search the web for information. Uses DuckDuckGo search engine (no API key required).",
    parameters={
        "query": {
            "type": "string",
            "description": "Search query",
        },
        "max_results": {
            "type": "integer",
            "description": "Number of results to return (default: 10, max: 30)",
            "default": 10,
        },
    },
    required_fields=["query"],
    rate_limit_per_minute=50,
    timeout_seconds=20,
)

# ============================================================================
# DOCUMENT PROCESSING
# ============================================================================

PDF_PARSER_TOOL = ToolDefinition(
    name="parse_pdf",
    description="Extract text content from PDF files. Returns text by section (title, abstract, body, references).",
    parameters={
        "file_path": {
            "type": "string",
            "description": "Path to PDF file or URL to download PDF from",
        },
        "extract_tables": {
            "type": "boolean",
            "description": "Also extract tables as structured data",
            "default": False,
        },
        "max_pages": {
            "type": "integer",
            "description": "Maximum pages to extract (None for all)",
            "default": None,
        },
    },
    required_fields=["file_path"],
    rate_limit_per_minute=30,
    timeout_seconds=60,
)

# ============================================================================
# RAG & ANALYSIS TOOLS
# ============================================================================

VECTOR_DB_SEARCH_TOOL = ToolDefinition(
    name="search_vector_db",
    description="Semantic search across stored documents using vector embeddings. Returns most relevant paper sections.",
    parameters={
        "query": {
            "type": "string",
            "description": "Natural language query for semantic search",
        },
        "top_k": {
            "type": "integer",
            "description": "Number of results to return (default: 5)",
            "default": 5,
        },
        "similarity_threshold": {
            "type": "number",
            "description": "Minimum similarity score (0-1, default: 0.7)",
            "default": 0.7,
        },
        "source_type": {
            "type": "string",
            "enum": ["all", "arxiv", "news", "web"],
            "description": "Filter by source type",
            "default": "all",
        },
    },
    required_fields=["query"],
    rate_limit_per_minute=100,
    timeout_seconds=10,
)

CONTRADICTION_DETECTOR_TOOL = ToolDefinition(
    name="detect_contradictions",
    description="Analyze sources for contradictory claims about the same topic. Returns contradiction analysis with source comparison.",
    parameters={
        "sources": {
            "type": "array",
            "items": {"type": "string"},
            "description": "List of source IDs or text snippets to compare",
        },
        "topic": {
            "type": "string",
            "description": "Main topic to analyze for contradictions",
        },
    },
    required_fields=["sources", "topic"],
    rate_limit_per_minute=20,
    timeout_seconds=30,
)

SOURCE_VERIFIER_TOOL = ToolDefinition(
    name="verify_source",
    description="Verify source credibility, check URL accessibility, and assess source authority.",
    parameters={
        "source_id": {
            "type": "string",
            "description": "Source identifier (DOI, URL, arXiv ID, etc.)",
        },
        "source_type": {
            "type": "string",
            "enum": ["arxiv", "doi", "url", "news"],
            "description": "Type of source",
        },
    },
    required_fields=["source_id", "source_type"],
    rate_limit_per_minute=100,
    timeout_seconds=15,
)

# ============================================================================
# TOOL REGISTRY
# ============================================================================

ALL_TOOLS = [
    ARXIV_SEARCH_TOOL,
    SEMANTIC_SCHOLAR_TOOL,
    NEWSAPI_SEARCH_TOOL,
    WEB_SEARCH_TOOL,
    PDF_PARSER_TOOL,
    VECTOR_DB_SEARCH_TOOL,
    CONTRADICTION_DETECTOR_TOOL,
    SOURCE_VERIFIER_TOOL,
]

TOOL_MAP = {tool.name: tool for tool in ALL_TOOLS}


def get_tool_schema(tool_name: str) -> Optional[Dict[str, Any]]:
    """Get OpenAI function schema for a tool."""
    if tool_name in TOOL_MAP:
        return TOOL_MAP[tool_name].to_dict()
    return None


def get_tools_by_agent(agent_type: str) -> List[ToolDefinition]:
    """Get available tools for specific agent type."""
    tools_map = {
        "paper_researcher": [
            ARXIV_SEARCH_TOOL,
            SEMANTIC_SCHOLAR_TOOL,
            PDF_PARSER_TOOL,
            VECTOR_DB_SEARCH_TOOL,
        ],
        "news_researcher": [
            NEWSAPI_SEARCH_TOOL,
            WEB_SEARCH_TOOL,
            VECTOR_DB_SEARCH_TOOL,
        ],
        "web_researcher": [
            WEB_SEARCH_TOOL,
            VECTOR_DB_SEARCH_TOOL,
        ],
        "synthesis_agent": [
            VECTOR_DB_SEARCH_TOOL,
            CONTRADICTION_DETECTOR_TOOL,
        ],
        "validation_agent": [
            SOURCE_VERIFIER_TOOL,
            CONTRADICTION_DETECTOR_TOOL,
        ],
    }
    return tools_map.get(agent_type, [])
