"""
Session management for active research operations.
Handles creation, update, cleanup of research sessions.
"""

import logging
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import asyncio

from src.core.types import ResearchState
from src.core.settings import get_settings
from src.storage.json_store import JSONFileStore

logger = logging.getLogger(__name__)


class SessionManager:
    """
    Manages active research sessions.
    - Tracks session lifecycle: created -> in_progress -> completed
    - Stores session state to disk
    - Auto-cleanup of expired sessions
    - In-memory cache for fast access
    """

    def __init__(self):
        """Initialize session manager with JSON file backend."""
        settings = get_settings()
        self.store = JSONFileStore(base_dir=settings.data_dir)
        self.session_dir = settings.session_dir
        self.max_concurrent = settings.session_max_concurrent
        self.session_timeout_hours = settings.session_timeout_hours
        self.cleanup_interval_hours = settings.session_cleanup_interval_hours
        
        # In-memory cache: {session_id: ResearchState}
        self._memory_cache: Dict[str, ResearchState] = {}
        self._lock = asyncio.Lock()
        self._cleanup_task = None

    async def initialize(self) -> None:
        """Start background cleanup task."""
        if self._cleanup_task is None:
            self._cleanup_task = asyncio.create_task(self._cleanup_loop())
            logger.info("Session cleanup task started")

    async def shutdown(self) -> None:
        """Stop background cleanup task and flush all sessions."""
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
        
        # Flush all sessions to disk
        for session_id in list(self._memory_cache.keys()):
            await self.save_session(session_id)

    async def create_session(self, query: str, research_depth: str = "deep") -> str:
        """
        Create new research session.
        Returns: session_id (UUID)
        """
        async with self._lock:
            # Check concurrent limit
            if len(self._memory_cache) >= self.max_concurrent:
                raise RuntimeError(
                    f"Max concurrent sessions ({self.max_concurrent}) reached"
                )
            
            session_id = str(uuid.uuid4())
            
            # Initialize new state
            state: ResearchState = {
                "session_id": session_id,
                "query": query,
                "research_report": None,
                "messages": [],
                "papers_found": [],
                "news_articles": [],
                "web_sources": [],
                "key_findings": [],
                "contradictions": [],
                "current_agent": "supervisor",
                "execution_trace": [],
                "verified_sources": [],
                "research_depth": research_depth,
                "start_time": datetime.now(),
                "max_iterations": 10,
                "current_iteration": 0,
                "error_messages": [],
            }
            
            # Cache in memory
            self._memory_cache[session_id] = state
            
            # Persist to disk
            await self.store.save(f"sessions/{session_id}/state", state)
            
            logger.info(f"Created session: {session_id} for query: {query}")
            return session_id

    async def get_session(self, session_id: str) -> Optional[ResearchState]:
        """Get session state (from memory cache or disk)."""
        async with self._lock:
            # Try memory cache first
            if session_id in self._memory_cache:
                return self._memory_cache[session_id]
            
            # Load from disk
            state = await self.store.load(f"sessions/{session_id}/state")
            if state:
                self._memory_cache[session_id] = state
            
            return state

    async def update_session(self, session_id: str, state: ResearchState) -> None:
        """Update session state (in memory, periodic flush to disk)."""
        async with self._lock:
            self._memory_cache[session_id] = state
            # Flush immediately to ensure data isn't lost
            await self.store.save(f"sessions/{session_id}/state", state)

    async def save_session(self, session_id: str) -> None:
        """Manually flush session to disk."""
        async with self._lock:
            if session_id in self._memory_cache:
                state = self._memory_cache[session_id]
                await self.store.save(f"sessions/{session_id}/state", state)

    async def complete_session(self, session_id: str) -> None:
        """Mark session as completed."""
        state = await self.get_session(session_id)
        if state:
            state["research_report"] = {
                "status": "completed",
                "completed_at": datetime.now().isoformat(),
            }
            await self.update_session(session_id, state)
            logger.info(f"Session completed: {session_id}")

    async def delete_session(self, session_id: str) -> None:
        """Delete session and cleanup files."""
        async with self._lock:
            if session_id in self._memory_cache:
                del self._memory_cache[session_id]
        
        await self.store.delete(f"sessions/{session_id}/state")
        logger.info(f"Session deleted: {session_id}")

    async def list_sessions(self, status: Optional[str] = None) -> list[str]:
        """List all session IDs, optionally filtered by status."""
        keys = await self.store.list_keys("sessions")
        session_ids = [k.replace("sessions/", "").replace("/state", "") for k in keys]
        
        if status:
            filtered = []
            for session_id in session_ids:
                state = await self.get_session(session_id)
                if state and state.get("research_report", {}).get("status") == status:
                    filtered.append(session_id)
            return filtered
        
        return session_ids

    async def _cleanup_loop(self) -> None:
        """Background task to cleanup old sessions periodically."""
        try:
            while True:
                # Sleep for cleanup interval
                await asyncio.sleep(self.cleanup_interval_hours * 3600)
                
                # Run cleanup
                cutoff_hours = self.session_timeout_hours
                deleted_count = await self.store.cleanup_old("sessions", cutoff_hours)
                
                if deleted_count > 0:
                    logger.info(f"Cleaned up {deleted_count} old sessions")
                
                # Also clear from memory cache
                async with self._lock:
                    expired_ids = []
                    for session_id, state in self._memory_cache.items():
                        if state.get("start_time"):
                            elapsed = datetime.now() - state["start_time"]
                            if elapsed > timedelta(hours=cutoff_hours):
                                expired_ids.append(session_id)
                    
                    for session_id in expired_ids:
                        del self._memory_cache[session_id]
        except asyncio.CancelledError:
            logger.info("Session cleanup loop cancelled")

    async def get_session_stats(self) -> Dict[str, Any]:
        """Get statistics about all sessions."""
        async with self._lock:
            total = len(self._memory_cache)
            in_progress = sum(
                1 for s in self._memory_cache.values() 
                if s.get("research_report") is None
            )
            completed = total - in_progress
            
            return {
                "total_sessions": total,
                "in_progress": in_progress,
                "completed": completed,
                "memory_cache_size": len(self._memory_cache),
            }
