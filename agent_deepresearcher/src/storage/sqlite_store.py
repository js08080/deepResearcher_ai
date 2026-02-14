"""
SQLite-based storage implementation (stub for future scaling).
Implement this when MVP reaches 1000+ concurrent sessions.
"""

from typing import Dict, Any, Optional


class SQLiteStore:
    """
    SQLite-based storage for production scaling.
    Drop-in replacement for JSONFileStore with same interface.
    
    Benefits over JSON files at scale:
    - Better query performance for listing keys
    - ACID transactions
    - Better concurrency handling
    - Automatic cleanup with SQL triggers
    
    Implementation TODO:
    - Schema: CREATE TABLE state (key TEXT PRIMARY KEY, value JSONB, created_at TIMESTAMP, updated_at TIMESTAMP)
    - Methods: save(), load(), delete(), exists(), list_keys(), cleanup_old()
    - Connection pooling and async support using aiosqlite
    """

    async def save(self, key: str, value: Dict[str, Any]) -> None:
        raise NotImplementedError("SQLiteStore coming in v0.2")

    async def load(self, key: str) -> Optional[Dict[str, Any]]:
        raise NotImplementedError("SQLiteStore coming in v0.2")

    async def delete(self, key: str) -> None:
        raise NotImplementedError("SQLiteStore coming in v0.2")

    async def exists(self, key: str) -> bool:
        raise NotImplementedError("SQLiteStore coming in v0.2")

    async def list_keys(self, prefix: str = "") -> list[str]:
        raise NotImplementedError("SQLiteStore coming in v0.2")

    async def cleanup_old(self, prefix: str, older_than_hours: int) -> int:
        raise NotImplementedError("SQLiteStore coming in v0.2")
