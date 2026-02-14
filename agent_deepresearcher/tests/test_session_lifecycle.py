"""
Integration tests for session management.
"""

import pytest
from datetime import datetime, timedelta
from src.orchestration.session_manager import SessionManager
from src.core.types import ResearchState


@pytest.fixture
async def manager():
    """Create session manager for tests."""
    mgr = SessionManager()
    await mgr.initialize()
    yield mgr
    await mgr.shutdown()


@pytest.mark.asyncio
class TestSessionManager:
    """Test session management."""

    async def test_create_session(self, manager):
        """Test creating a session."""
        query = "test research query"
        session_id = await manager.create_session(query)

        assert session_id is not None
        assert len(session_id) > 0

        # Verify session exists
        state = await manager.get_session(session_id)
        assert state is not None
        assert state["query"] == query
        assert state["status"] is None  # Not completed yet

    async def test_get_session(self, manager):
        """Test retrieving session."""
        query = "test query"
        session_id = await manager.create_session(query)

        # First get loads from disk
        state = await manager.get_session(session_id)
        assert state is not None

        # Second get uses memory cache
        state2 = await manager.get_session(session_id)
        assert state2 == state

    async def test_update_session(self, manager):
        """Test updating session state."""
        session_id = await manager.create_session("test")
        state = await manager.get_session(session_id)

        # Modify state
        state["papers_found"].append({"title": "Paper 1"})
        await manager.update_session(session_id, state)

        # Verify update persisted
        reloaded = await manager.get_session(session_id)
        assert len(reloaded["papers_found"]) == 1

    async def test_complete_session(self, manager):
        """Test marking session as completed."""
        session_id = await manager.create_session("test")
        await manager.complete_session(session_id)

        state = await manager.get_session(session_id)
        assert state["research_report"] is not None
        assert state["research_report"]["status"] == "completed"

    async def test_delete_session(self, manager):
        """Test deleting session."""
        session_id = await manager.create_session("test")
        await manager.delete_session(session_id)

        state = await manager.get_session(session_id)
        assert state is None

    async def test_list_sessions(self, manager):
        """Test listing sessions."""
        # Create multiple sessions
        id1 = await manager.create_session("query1")
        id2 = await manager.create_session("query2")

        sessions = await manager.list_sessions()
        assert len(sessions) >= 2
        assert id1 in sessions
        assert id2 in sessions

    async def test_max_concurrent_limit(self, manager, monkeypatch):
        """Test max concurrent session limit."""
        # Set limit to 1 for testing
        monkeypatch.setattr(manager, "max_concurrent", 1)

        # Create first session - should work
        id1 = await manager.create_session("query1")
        assert id1 is not None

        # Try to create second - should fail
        with pytest.raises(RuntimeError):
            await manager.create_session("query2")

    async def test_session_stats(self, manager):
        """Test getting session statistics."""
        await manager.create_session("query1")
        await manager.create_session("query2")

        stats = await manager.get_session_stats()
        assert stats["total_sessions"] == 2
        assert stats["in_progress"] == 2
        assert stats["completed"] == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
