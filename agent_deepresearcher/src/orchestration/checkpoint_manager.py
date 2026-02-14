"""
Checkpoint management for agent execution traces.
Persists each agent step for debugging and resume capability.
"""

import logging
from datetime import datetime
from typing import Dict, Any, Optional

from src.core.types import ExecutionStep
from src.core.settings import get_settings
from src.storage.json_store import JSONFileStore

logger = logging.getLogger(__name__)


class CheckpointManager:
    """
    Manages execution checkpoints for research traces.
    - One file per agent step
    - Organized by run_id/step_number
    - Enables debugging and complex research reconstruction
    """

    def __init__(self):
        """Initialize checkpoint manager."""
        settings = get_settings()
        self.store = JSONFileStore(base_dir=settings.data_dir)
        self.checkpoint_dir = settings.checkpoint_dir

    async def save_checkpoint(
        self,
        session_id: str,
        step_number: int,
        agent_name: str,
        action: str,
        tool_used: Optional[str],
        input_data: Dict[str, Any],
        result_summary: str,
        status: str,
        error_message: Optional[str] = None,
    ) -> None:
        """Save execution checkpoint."""
        checkpoint: ExecutionStep = {
            "timestamp": datetime.now().isoformat(),
            "agent_name": agent_name,
            "action": action,
            "tool_used": tool_used,
            "input_data": input_data,
            "result_summary": result_summary,
            "status": status,
            "error_message": error_message,
            "duration_seconds": 0.0,  # Will be populated by orchestrator
        }

        key = f"checkpoints/{session_id}/{step_number:04d}"
        await self.store.save(key, checkpoint)
        logger.debug(f"Saved checkpoint: {session_id}/{step_number:04d}")

    async def load_checkpoint(
        self, session_id: str, step_number: int
    ) -> Optional[ExecutionStep]:
        """Load specific checkpoint."""
        key = f"checkpoints/{session_id}/{step_number:04d}"
        return await self.store.load(key)

    async def load_session_trace(self, session_id: str) -> list[ExecutionStep]:
        """Load all checkpoints for a session in order."""
        keys = await self.store.list_keys(f"checkpoints/{session_id}")
        
        checkpoints = []
        for key in sorted(keys):  # Sort by step number
            checkpoint = await self.store.load(key)
            if checkpoint:
                checkpoints.append(checkpoint)
        
        return checkpoints

    async def delete_session_checkpoints(self, session_id: str) -> int:
        """Delete all checkpoints for a session. Returns count deleted."""
        keys = await self.store.list_keys(f"checkpoints/{session_id}")
        count = 0
        for key in keys:
            await self.store.delete(key)
            count += 1
        
        logger.debug(f"Deleted {count} checkpoints for session {session_id}")
        return count
