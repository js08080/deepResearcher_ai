"""Storage abstraction layer for state persistence."""

from .base import StateStore
from .json_store import JSONFileStore

__all__ = ["StateStore", "JSONFileStore"]
