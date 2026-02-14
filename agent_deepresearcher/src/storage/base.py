"""
Abstract storage interface allowing backend swapping.
"""

from typing import Protocol, Dict, Any, Optional


class StateStore(Protocol):
    """
    Generic storage protocol for state persistence.
    Implementations can use JSON files, SQLite, PostgreSQL, etc.
    """

    async def save(self, key: str, value: Dict[str, Any]) -> None:
        """Save value with given key."""
        ...

    async def load(self, key: str) -> Optional[Dict[str, Any]]:
        """Load value by key, return None if not found."""
        ...

    async def delete(self, key: str) -> None:
        """Delete value by key."""
        ...

    async def exists(self, key: str) -> bool:
        """Check if key exists."""
        ...

    async def list_keys(self, prefix: str = "") -> list[str]:
        """List all keys, optionally filtered by prefix."""
        ...

    async def cleanup_old(self, prefix: str, older_than_hours: int) -> int:
        """Delete entries older than specified hours. Returns count deleted."""
        ...
