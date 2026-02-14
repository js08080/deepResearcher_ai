"""
Report Agent - Generates comprehensive research reports.
Compiles all findings into structured, formatted reports.
"""

import logging
import time
from typing import Dict, Any
from datetime import datetime

from src.core.types import ResearchState
from src.core.llm_provider import OpenRouterProvider
from src.agents.base_agent import ResearchAgent
from src.analysis.analyzers import SourceVerifier

logger = logging.getLogger(__name__)


class ReportAgent(ResearchAgent):
    """
    Compiles research findings into structured, formatted reports.
    Generates JSON, Markdown, and other output formats.
    """

    def __init__(self, llm_provider: OpenRouterProvider):
        """Initialize report agent."""
        super().__init__(
            name="Reporter",
            llm_provider=llm_provider,
            tools=[],
            description="Compiles findings into structured research reports",
        )
        self.source_verifier = SourceVerifier()

    async def execute(self, state: ResearchState) -> ResearchState:
        """
        Execute report generation workflow.

        1. Compile all findings
        2. Verify sources with credibility assessment
        3. Generate structured report JSON
        4. Create narrative summary
        5. Format bibliography
        6. Set research_report field
        7. Return completed state
        """
        start_time = time.time()

        try:
            logger.info("[Reporter] Generating research report")

            # Build report structure
            report = await self._generate_report_structure(state)

            # Generate narrative summary
            report["executive_summary"] = await self._generate_summary(state)

            # Verify sources and add credibility information
            verified_papers = []
            for p in state["papers_found"]:
                verification = await self.source_verifier.verify_source(
                    source_id=p.get("arxiv_id", "unknown"),
                    source_type="arxiv"
                )
                verified_papers.append({
                    "title": p.get("title"),
                    "authors": p.get("authors"),
                    "arxiv_id": p.get("arxiv_id"),
                    "url": p.get("url"),
                    "relevance": p.get("relevance_score"),
                    "credibility": verification.get("credibility", "unknown"),
                    "authority_score": verification.get("authority_score", 0),
                })

            verified_news = []
            for n in state["news_articles"]:
                verification = await self.source_verifier.verify_source(
                    source_id=n.get("url", "unknown"),
                    source_type="news"
                )
                verified_news.append({
                    "title": n.get("title"),
                    "source": n.get("source_name"),
                    "url": n.get("url"),
                    "credibility": verification.get("credibility", "unknown"),
                    "authority_score": verification.get("authority_score", 0),
                })

            verified_web = []
            for w in state["web_sources"]:
                verification = await self.source_verifier.verify_source(
                    source_id=w.get("url", "unknown"),
                    source_type="web"
                )
                verified_web.append({
                    "title": w.get("title"),
                    "domain": w.get("domain"),
                    "url": w.get("url"),
                    "authority": w.get("domain_authority"),
                    "credibility": verification.get("credibility", "unknown"),
                    "authority_score": verification.get("authority_score", 0),
                })

            # Format sources
            report["sources"] = {
                "papers": verified_papers,
                "news": verified_news,
                "web": verified_web,
            }

            # Add findings and contradictions
            report["key_findings"] = state["key_findings"]
            report["contradictions"] = state["contradictions"]

            # Add source credibility summary
            report["source_analysis"] = {
                "total_sources": (
                    len(verified_papers) + len(verified_news) + len(verified_web)
                ),
                "average_credibility_score": await self._calculate_avg_credibility(
                    verified_papers + verified_news + verified_web
                ),
                "credibility_breakdown": {
                    "high": len([s for s in (verified_papers + verified_news + verified_web) 
                               if s.get("credibility") == "high"]),
                    "medium": len([s for s in (verified_papers + verified_news + verified_web)
                                 if s.get("credibility") == "medium"]),
                    "low": len([s for s in (verified_papers + verified_news + verified_web)
                              if s.get("credibility") == "low"]),
                    "unknown": len([s for s in (verified_papers + verified_news + verified_web)
                                  if s.get("credibility") == "unknown"]),
                },
            }

            # Set the report
            state["research_report"] = report

            duration = time.time() - start_time

            state = await self._log_execution(
                state,
                action="Generated report",
                tool_used="report_generator",
                result_summary=f"Compiled report with {len(state['key_findings'])} findings, verified {report['source_analysis']['total_sources']} sources",
                status="success",
                duration_seconds=duration,
            )

        except Exception as e:
            logger.error(f"[Reporter] Error: {e}", exc_info=True)
            state = await self._log_execution(
                state,
                action="Generate report",
                status="failed",
                error_message=str(e),
                duration_seconds=time.time() - start_time,
            )

        state["current_iteration"] += 1
        return state

    async def _generate_report_structure(self, state: ResearchState) -> Dict[str, Any]:
        """
        Generate the base report structure.

        Returns report dict with metadata
        """
        report: Dict[str, Any] = {
            "metadata": {
                "title": f"Research Report: {state['query']}",
                "generated_at": datetime.now().isoformat(),
                "session_id": state["session_id"],
                "research_depth": state["research_depth"],
                "total_iterations": state["current_iteration"],
            },
            "executive_summary": "",
            "sources": {},
            "key_findings": [],
            "contradictions": [],
            "methodology": {
                "agents_used": ["Retriever", "Analyzer", "Insight", "Reporter"],
                "iterations": state["current_iteration"],
                "total_sources": (
                    len(state["papers_found"])
                    + len(state["news_articles"])
                    + len(state["web_sources"])
                ),
            },
        }
        return report

    async def _generate_summary(self, state: ResearchState) -> str:
        """
        Generate executive summary using LLM.

        Returns summary text
        """
        system_prompt = (
            "You are a research report writer. Create a concise, professional "
            "executive summary that captures the essence of research findings."
        )

        findings_text = "\n".join(
            [f"- {f.get('finding', 'Unknown')}" for f in state["key_findings"][:5]]
        )

        user_message = (
            f"Generate a brief executive summary for research on: {state['query']}\n\n"
            f"Key findings:\n{findings_text}\n\n"
            "Summary should be 150-250 words and professional in tone."
        )

        try:
            response = await self.call_llm(
                system_prompt, user_message, temperature=0.7, max_tokens=500
            )
            summary = self._extract_text_response(response)
            return summary

        except Exception as e:
            logger.warning(f"Summary generation failed: {e}")
            return f"Research on {state['query']} revealed {len(state['key_findings'])} key findings."

    async def _calculate_avg_credibility(self, sources: list) -> float:
        """Calculate average credibility score for sources."""
        if not sources:
            return 0.0
        
        credibility_map = {"high": 0.9, "medium": 0.7, "low": 0.3, "unknown": 0.5}
        total_score = sum(
            credibility_map.get(s.get("credibility", "unknown"), 0.5)
            for s in sources
        )
        return round(total_score / len(sources), 2)

    async def export_markdown(self, report: Dict[str, Any], filepath: str) -> None:
        """
        Export report as Markdown with source credibility.

        Args:
            report: Report dict
            filepath: Output file path
        """
        content = f"""# {report['metadata']['title']}

**Generated:** {report['metadata']['generated_at']}  
**Session ID:** {report['metadata']['session_id']}  
**Research Depth:** {report['metadata']['research_depth']}

## Source Quality Assessment

"""
        source_analysis = report.get("source_analysis", {})
        if source_analysis:
            content += f"""
**Total Sources:** {source_analysis.get('total_sources', 0)}  
**Average Credibility:** {source_analysis.get('average_credibility_score', 0):.2f}/1.0

**Credibility Breakdown:**
- High: {source_analysis.get('credibility_breakdown', {}).get('high', 0)}
- Medium: {source_analysis.get('credibility_breakdown', {}).get('medium', 0)}
- Low: {source_analysis.get('credibility_breakdown', {}).get('low', 0)}
- Unknown: {source_analysis.get('credibility_breakdown', {}).get('unknown', 0)}

"""

        content += "\n## Executive Summary\n\n"
        content += f"{report.get('executive_summary', 'Summary pending...')}\n"

        content += "\n## Key Findings\n\n"
        for finding in report.get("key_findings", []):
            confidence = finding.get("confidence", 0)
            finding_type = finding.get("type", "finding")
            content += f"- **{finding.get('finding')}** ({'hypothesis' if finding_type == 'hypothesis' else 'finding'}, confidence: {confidence*100:.0f}%)\n"

        if report.get("contradictions"):
            content += "\n## Contradictions Found\n\n"
            for contradiction in report["contradictions"]:
                content += (
                    f"**{contradiction.get('topic')}:**\n"
                    f"- Source A: {contradiction.get('source_a')} - "
                    f'"{contradiction.get("claim_a")}"\n'
                    f"- Source B: {contradiction.get('source_b')} - "
                    f'"{contradiction.get("claim_b")}"\n\n'
                )

        content += "\n## Sources\n\n### Academic Papers\n"
        for paper in report.get("sources", {}).get("papers", []):
            credibility = paper.get('credibility', 'unknown').upper()
            content += (
                f"- [{paper.get('title')}]({paper.get('url')}) "
                f"(arXiv: {paper.get('arxiv_id')}, Credibility: {credibility})\n"
            )

        content += "\n### News Articles\n"
        for article in report.get("sources", {}).get("news", []):
            credibility = article.get('credibility', 'unknown').upper()
            content += (
                f"- [{article.get('title')}]({article.get('url')}) "
                f"({article.get('source')}, Credibility: {credibility})\n"
            )

        content += "\n### Web Sources\n"
        for web_source in report.get("sources", {}).get("web", []):
            credibility = web_source.get('credibility', 'unknown').upper()
            content += (
                f"- [{web_source.get('title')}]({web_source.get('url')}) "
                f"(Credibility: {credibility})\n"
            )

        content += f"\n---\n\n## Methodology\n\n"
        methodology = report.get("methodology", {})
        content += f"**Agents Used:** {', '.join(methodology.get('agents_used', []))}\n"
        content += f"**Iterations:** {methodology.get('iterations', 0)}\n"
        content += f"**Total Sources Analyzed:** {methodology.get('total_sources', 0)}\n"

        # Write file
        import pathlib

        pathlib.Path(filepath).write_text(content, encoding="utf-8")
        logger.info(f"Report exported to {filepath}")
