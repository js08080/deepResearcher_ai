"""
Tool Executor - Executes tool calls from agent decisions.
Provides implementation for all defined research tools.
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

from src.tools.definitions import TOOL_MAP

logger = logging.getLogger(__name__)


class ToolExecutor:
    """
    Executes tool calls from agent decisions.
    Routes tool calls to appropriate implementations.
    """

    def __init__(self):
        """Initialize tool executor."""
        self.tool_map = TOOL_MAP
        logger.info(f"ToolExecutor initialized with {len(TOOL_MAP)} tools")

    async def execute(
        self,
        tool_name: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute a tool call.

        Args:
            tool_name: Name of tool to execute
            **kwargs: Tool parameters

        Returns:
            Tool result dict
        """
        # Validate tool exists
        if tool_name not in self.tool_map:
            logger.error(f"Unknown tool: {tool_name}")
            return {"error": f"Tool '{tool_name}' not found"}

        # Validate parameters
        if not self._validate_parameters(tool_name, **kwargs):
            return {"error": f"Invalid parameters for {tool_name}"}

        try:
            logger.info(f"Executing tool: {tool_name} with params: {list(kwargs.keys())}")

            # Route to appropriate executor
            if tool_name == "search_arxiv":
                return await self._search_arxiv(**kwargs)
            elif tool_name == "search_semantic_scholar":
                return await self._search_semantic_scholar(**kwargs)
            elif tool_name == "search_news":
                return await self._search_news(**kwargs)
            elif tool_name == "web_search":
                return await self._web_search(**kwargs)
            elif tool_name == "parse_pdf":
                return await self._parse_pdf(**kwargs)
            elif tool_name == "search_vector_db":
                return await self._search_vector_db(**kwargs)
            elif tool_name == "detect_contradictions":
                return await self._detect_contradictions(**kwargs)
            elif tool_name == "verify_source":
                return await self._verify_source(**kwargs)
            else:
                return {"error": f"Tool '{tool_name}' not implemented"}

        except Exception as e:
            logger.error(f"Error executing {tool_name}: {e}", exc_info=True)
            return {"error": str(e), "tool": tool_name}

    def _validate_parameters(self, tool_name: str, **kwargs) -> bool:
        """
        Validate tool parameters against definition.

        Args:
            tool_name: Name of tool
            **kwargs: Parameters to validate

        Returns:
            True if valid, False otherwise
        """
        if tool_name not in self.tool_map:
            return False

        tool = self.tool_map[tool_name]
        required = tool.required_fields

        # Check all required fields present
        for field in required:
            if field not in kwargs:
                logger.warning(f"Missing required field '{field}' for tool '{tool_name}'")
                return False

        return True

    # ========================================================================
    # RETRIEVAL TOOL IMPLEMENTATIONS
    # ========================================================================

    async def _search_arxiv(
        self,
        query: str,
        max_results: int = 10,
        sort_by: str = "relevance",
    ) -> Dict[str, Any]:
        """Search arXiv for academic papers."""
        try:
            import arxiv

            client = arxiv.Client()
            results = []

            for paper in client.results(
                arxiv.Search(query=query, max_results=max_results, sort_by=sort_by)
            ):
                results.append({
                    "arxiv_id": paper.entry_id.split("/abs/")[-1],
                    "title": paper.title,
                    "authors": [a.name for a in paper.authors],
                    "published_date": paper.published.isoformat(),
                    "abstract": paper.summary,
                    "pdf_url": paper.pdf_url,
                    "url": paper.entry_id,
                    "retrieved_at": datetime.now().isoformat(),
                })

            logger.info(f"arXiv search returned {len(results)} papers for: {query}")
            return {"results": results, "count": len(results)}

        except ImportError:
            logger.error("arxiv package not installed")
            return {"error": "arXiv API not available"}
        except Exception as e:
            logger.error(f"arXiv search failed: {e}")
            return {"error": str(e)}

    async def _search_semantic_scholar(
        self,
        query: str,
        max_results: int = 10,
        fields: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Search Semantic Scholar for papers with citations."""
        # Implementation would require Semantic Scholar API setup
        return {
            "results": [],
            "error": "Semantic Scholar integration pending API setup"
        }

    async def _search_news(
        self,
        query: str,
        language: str = "en",
        sort_by: str = "relevance",
        max_results: int = 10,
    ) -> Dict[str, Any]:
        """Search news articles using NewsAPI."""
        # Implementation would require NewsAPI key
        return {
            "results": [],
            "error": "NewsAPI integration pending API key setup"
        }

    async def _web_search(
        self,
        query: str,
        max_results: int = 10,
    ) -> Dict[str, Any]:
        """Web search using DuckDuckGo (no API key required)."""
        try:
            from duckduckgo_search import DDGS

            results = []
            ddgs = DDGS()

            for result in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": result.get("title"),
                    "url": result.get("href"),
                    "snippet": result.get("body"),
                    "domain": result.get("href", "").split("/")[2] if result.get("href") else "",
                    "retrieved_at": datetime.now().isoformat(),
                })

            logger.info(f"Web search returned {len(results)} results for: {query}")
            return {"results": results, "count": len(results)}

        except ImportError:
            logger.error("duckduckgo-search package not installed")
            return {"error": "Web search API not available"}
        except Exception as e:
            logger.error(f"Web search failed: {e}")
            return {"error": str(e)}

    # ========================================================================
    # DOCUMENT PROCESSING
    # ========================================================================

    async def _parse_pdf(
        self,
        file_path: str,
        extract_tables: bool = False,
        max_pages: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Extract text content from PDF files."""
        try:
            import pdfplumber

            extracted = {
                "title": "",
                "text_by_page": [],
                "tables": [] if extract_tables else None,
            }

            with pdfplumber.open(file_path) as pdf:
                pages_to_process = pdf.pages[:max_pages] if max_pages else pdf.pages

                for page in pages_to_process:
                    extracted["text_by_page"].append(page.extract_text())

                    if extract_tables:
                        tables = page.extract_tables()
                        if tables:
                            extracted["tables"].extend(tables)

            logger.info(f"Extracted text from {len(extracted['text_by_page'])} pages")
            return {
                "success": True,
                "page_count": len(extracted["text_by_page"]),
                "content": extracted,
            }

        except ImportError:
            logger.error("pdfplumber package not installed")
            return {"error": "PDF parsing not available"}
        except Exception as e:
            logger.error(f"PDF parsing failed: {e}")
            return {"error": str(e)}

    # ========================================================================
    # RAG & ANALYSIS TOOLS
    # ========================================================================

    async def _search_vector_db(
        self,
        query: str,
        top_k: int = 5,
        similarity_threshold: float = 0.7,
        source_type: str = "all",
    ) -> Dict[str, Any]:
        """Semantic search across vector database."""
        # Would be implemented after RAG pipeline is set up
        return {
            "results": [],
            "error": "Vector DB not yet initialized"
        }

    async def _detect_contradictions(
        self,
        sources: List[str],
        topic: str,
    ) -> Dict[str, Any]:
        """Analyze sources for contradictory claims."""
        return {
            "contradictions": [],
            "analysis_complete": False,
            "note": "Requires LLM analysis implementation"
        }

    async def _verify_source(
        self,
        source_id: str,
        source_type: str,
    ) -> Dict[str, Any]:
        """Verify source credibility and accessibility."""
        return {
            "source_id": source_id,
            "accessible": True,
            "credibility_score": 0.5,
            "note": "Basic verification pending full implementation"
        }


# Global executor instance
_executor = None


def get_tool_executor() -> ToolExecutor:
    """Get or create global tool executor instance."""
    global _executor
    if _executor is None:
        _executor = ToolExecutor()
    return _executor
