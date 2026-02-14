"""
Unit tests for storage abstraction layer.
"""

import pytest
import json
import asyncio
from pathlib import Path
import tempfile
from src.storage.json_store import JSONFileStore


@pytest.fixture
def temp_dir():
    """Create temporary directory for tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def store(temp_dir):
    """Create JSONFileStore instance."""
    return JSONFileStore(base_dir=temp_dir)


@pytest.mark.asyncio
class TestJSONFileStore:
    """Test JSONFileStore implementation."""

    async def test_save_and_load(self, store):
        """Test saving and loading data."""
        key = "test/session/state"
        value = {"query": "test", "status": "created"}

        # Save
        await store.save(key, value)

        # Load
        loaded = await store.load(key)
        assert loaded == value

    async def test_load_nonexistent(self, store):
        """Test loading non-existent key."""
        result = await store.load("nonexistent/key")
        assert result is None

    async def test_exists(self, store):
        """Test exists check."""
        key = "test/exists"
        value = {"data": "test"}

        # Initially doesn't exist
        exists = await store.exists(key)
        assert exists is False

        # Save it
        await store.save(key, value)

        # Now exists
        exists = await store.exists(key)
        assert exists is True

    async def test_delete(self, store):
        """Test deleting data."""
        key = "test/delete"
        value = {"data": "test"}

        # Save
        await store.save(key, value)
        assert await store.exists(key) is True

        # Delete
        await store.delete(key)
        assert await store.exists(key) is False

    async def test_list_keys(self, store):
        """Test listing keys."""
        # Save multiple items
        await store.save("sessions/id1/state", {"id": "1"})
        await store.save("sessions/id2/state", {"id": "2"})
        await store.save("checkpoints/id1/0001", {"step": 1})

        # List all sessions
        keys = await store.list_keys("sessions")
        assert len(keys) == 2
        assert "sessions/id1/state" in keys
        assert "sessions/id2/state" in keys

    async def test_cleanup_old(self, store, temp_dir):
        """Test cleanup of old files."""
        import time

        # Save a file
        await store.save("sessions/old/state", {"data": "old"})

        # Make it old (modify timestamp)
        file_path = Path(temp_dir) / "sessions" / "old" / "state.json"
        old_time = time.time() - (8 * 3600)  # 8 hours ago
        Path(file_path).touch()
        import os
        os.utime(file_path, (old_time, old_time))

        # Cleanup files older than 7 hours
        deleted_count = await store.cleanup_old("sessions", older_than_hours=7)
        assert deleted_count >= 1
        assert await store.exists("sessions/old/state") is False

    async def test_invalid_key_format(self, store):
        """Test that invalid keys are rejected."""
        with pytest.raises(ValueError):
            await store.save("../etc/passwd", {"data": "hack"})

        with pytest.raises(ValueError):
            await store.load("/absolute/path")

    async def test_corruption_recovery(self, store, temp_dir):
        """Test handling of corrupted JSON files."""
        key = "test/corrupt"

        # Write corrupted JSON
        file_path = Path(temp_dir) / "test" / "corrupt.json"
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, "w") as f:
            f.write("{invalid json")

        # Should return None instead of crashing
        result = await store.load(key)
        assert result is None

    async def test_concurrent_operations(self, store):
        """Test concurrent save/load operations."""
        async def save_and_load(key):
            value = {"key": key}
            await store.save(key, value)
            loaded = await store.load(key)
            return loaded == value

        # Run 10 concurrent operations
        results = await asyncio.gather(*[save_and_load(f"concurrent/{i}") for i in range(10)])
        assert all(results)
        
        # Verify all were saved
        keys = await store.list_keys("concurrent")
        assert len(keys) == 10


@pytest.mark.asyncio
async def test_integration_session_lifecycle(temp_dir):
    """Integration test: full session lifecycle."""
    store = JSONFileStore(base_dir=temp_dir)

    # Create session
    session_id = "test-session-123"
    state = {
        "query": "quantum computing",
        "status": "created",
        "papers": [],
        "timestamp": "2026-02-14T10:00:00",
    }

    # Save initial state
    await store.save(f"sessions/{session_id}/state", state)

    # Update state
    state["papers"] = [{"title": "Paper 1", "authors": ["Author"]}]
    state["status"] = "completed"
    await store.save(f"sessions/{session_id}/state", state)

    # Save checkpoint
    checkpoint = {"step": 1, "agent": "paper_researcher", "result": "found 5 papers"}
    await store.save(f"checkpoints/{session_id}/0001", checkpoint)

    # Save metrics
    metrics = {"total_queries": 1, "status": "completed"}
    await store.save(f"metrics/2026-02-14", metrics)

    # Verify all data persisted
    loaded_state = await store.load(f"sessions/{session_id}/state")
    assert loaded_state["status"] == "completed"
    assert len(loaded_state["papers"]) == 1

    loaded_checkpoint = await store.load(f"checkpoints/{session_id}/0001")
    assert loaded_checkpoint["agent"] == "paper_researcher"

    # List and verify
    checkpoint_keys = await store.list_keys(f"checkpoints/{session_id}")
    assert len(checkpoint_keys) == 1

    # Cleanup
    deleted = await store.cleanup_old(f"checkpoints/{session_id}", older_than_hours=0)
    assert deleted >= 1
