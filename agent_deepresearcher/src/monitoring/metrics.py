"""
Metrics collection and reporting.
Writes daily metrics to JSON files (zero-cost monitoring).
"""

import json
import logging
from datetime import datetime, date
from pathlib import Path
from typing import Dict, Any

from src.core.settings import get_settings

logger = logging.getLogger(__name__)


class MetricsCollector:
    """
    Collect and persist research metrics to JSON files.
    - Daily metrics file
    - Real-time counter increments
    - Simple analytics via JSON file reading
    """

    def __init__(self):
        """Initialize metrics collector."""
        settings = get_settings()
        self.metrics_dir = Path(settings.metrics_dir)
        self.metrics_dir.mkdir(parents=True, exist_ok=True)
        
        self._daily_metrics = self._load_today_metrics()

    def _get_metrics_file(self, target_date: date = None) -> Path:
        """Get metrics file path for given date."""
        if target_date is None:
            target_date = date.today()
        
        filename = f"metrics_{target_date.isoformat()}.json"
        return self.metrics_dir / filename

    def _load_today_metrics(self) -> Dict[str, Any]:
        """Load today's metrics or initialize new."""
        metrics_file = self._get_metrics_file()
        
        if metrics_file.exists():
            try:
                with open(metrics_file) as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Could not load metrics: {e}")
        
        # Initialize new metrics
        return {
            "date": date.today().isoformat(),
            "total_queries": 0,
            "successful_queries": 0,
            "failed_queries": 0,
            "average_duration_sec": 0.0,
            "total_duration_sec": 0.0,
            "total_sources_retrieved": 0,
            "total_arxiv_papers": 0,
            "total_news_articles": 0,
            "total_web_sources": 0,
            "contradiction_count": 0,
            "api_errors": 0,
            "token_usage": {
                "input_tokens": 0,
                "output_tokens": 0,
            },
            "estimated_cost_usd": 0.0,
        }

    def _save_metrics(self) -> None:
        """Persist metrics to JSON file."""
        try:
            metrics_file = self._get_metrics_file()
            with open(metrics_file, "w") as f:
                json.dump(self._daily_metrics, f, indent=2)
            logger.debug(f"Saved metrics to {metrics_file}")
        except IOError as e:
            logger.error(f"Could not save metrics: {e}")

    def record_query(self, duration_sec: float, success: bool = True) -> None:
        """Record a research query execution."""
        self._daily_metrics["total_queries"] += 1
        
        if success:
            self._daily_metrics["successful_queries"] += 1
        else:
            self._daily_metrics["failed_queries"] += 1
        
        self._daily_metrics["total_duration_sec"] += duration_sec
        
        # Update average
        total = self._daily_metrics["total_queries"]
        if total > 0:
            self._daily_metrics["average_duration_sec"] = (
                self._daily_metrics["total_duration_sec"] / total
            )
        
        self._save_metrics()

    def record_sources(
        self,
        arxiv_count: int = 0,
        news_count: int = 0,
        web_count: int = 0,
    ) -> None:
        """Record retrieved sources."""
        self._daily_metrics["total_arxiv_papers"] += arxiv_count
        self._daily_metrics["total_news_articles"] += news_count
        self._daily_metrics["total_web_sources"] += web_count
        self._daily_metrics["total_sources_retrieved"] += (
            arxiv_count + news_count + web_count
        )
        self._save_metrics()

    def record_contradictions(self, count: int) -> None:
        """Record found contradictions."""
        self._daily_metrics["contradiction_count"] += count
        self._save_metrics()

    def record_api_error(self) -> None:
        """Record an API error."""
        self._daily_metrics["api_errors"] += 1
        self._save_metrics()

    def record_token_usage(
        self, input_tokens: int, output_tokens: int, cost_usd: float
    ) -> None:
        """Record LLM token usage."""
        self._daily_metrics["token_usage"]["input_tokens"] += input_tokens
        self._daily_metrics["token_usage"]["output_tokens"] += output_tokens
        self._daily_metrics["estimated_cost_usd"] += cost_usd
        self._save_metrics()

    def get_daily_stats(self) -> Dict[str, Any]:
        """Get current day's statistics."""
        return self._daily_metrics.copy()

    def get_all_metrics(self) -> Dict[str, Any]:
        """Get all historical metrics."""
        all_metrics = {}
        for metrics_file in sorted(self.metrics_dir.glob("metrics_*.json")):
            try:
                with open(metrics_file) as f:
                    data = json.load(f)
                    all_metrics[data["date"]] = data
            except (json.JSONDecodeError, IOError):
                pass
        
        return all_metrics
