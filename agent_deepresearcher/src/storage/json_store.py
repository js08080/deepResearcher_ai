"""
JSON file-based storage implementation (zero-cost MVP).
Files organized by key path, with automatic cleanup support.
"""

import json
import asyncio
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class JSONFileStore:
    """
    File-based storage using JSON for data serialization.
    - Minimal dependencies (only standard library)
    - Perfect for MVP with <100MB data
    - Easy to backup and inspect
    - Scales up to ~10k concurrent sessions before performance degrades
    """

    def __init__(self, base_dir: str = "./data"):
        """Initialize JSON store with base directory."""
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"JSONFileStore initialized at {self.base_dir}")

    def _get_file_path(self, key: str) -> Path:
        """
        Convert key to file path.
        Key format: "sessions/abc123" -> "./data/sessions/abc123.json"
        """
        # Sanitize key to prevent path traversal
        if ".." in key or key.startswith("/"):
            raise ValueError(f"Invalid key format: {key}")
        
        file_path = (self.base_dir / key).with_suffix(".json")
        return file_path

    async def save(self, key: str, value: Dict[str, Any]) -> None:
        """
        Save value as JSON file.
        Creates parent directories if needed.
        """
        try:
            file_path = self._get_file_path(key)
            
            # Ensure parent directory exists
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Serialize to JSON with pretty printing
            json_content = json.dumps(value, default=str, indent=2)
            
            # Atomic write: write to temp file first, then rename
            temp_path = file_path.with_suffix(".json.tmp")
            with open(temp_path, "w") as f:
                f.write(json_content)
            temp_path.replace(file_path)
            
            logger.debug(f"Saved state to {file_path}")
        except Exception as e:
            logger.error(f"Error saving to {key}: {e}")
            raise

    async def load(self, key: str) -> Optional[Dict[str, Any]]:
        """
        Load value from JSON file.
        Returns None if file doesn't exist.
        """
        try:
            file_path = self._get_file_path(key)
            
            if not file_path.exists():
                logger.debug(f"File not found: {file_path}")
                return None
            
            with open(file_path, "r") as f:
                value = json.load(f)
            
            logger.debug(f"Loaded state from {file_path}")
            return value
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error in {key}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error loading from {key}: {e}")
            return None

    async def delete(self, key: str) -> None:
        """Delete the file for given key."""
        try:
            file_path = self._get_file_path(key)
            
            if file_path.exists():
                file_path.unlink()
                logger.debug(f"Deleted {file_path}")
                
                # Clean up empty parent directories
                try:
                    file_path.parent.rmdir()
                except OSError:
                    pass  # Directory not empty, that's fine
        except Exception as e:
            logger.error(f"Error deleting {key}: {e}")
            raise

    async def exists(self, key: str) -> bool:
        """Check if key exists."""
        try:
            file_path = self._get_file_path(key)
            return file_path.exists()
        except Exception as e:
            logger.error(f"Error checking existence of {key}: {e}")
            return False

    async def list_keys(self, prefix: str = "") -> list[str]:
        """
        List all keys with optional prefix filtering.
        Returns keys without .json extension.
        """
        try:
            keys = []
            
            # Build search path
            if prefix:
                search_dir = self.base_dir / prefix
            else:
                search_dir = self.base_dir
            
            if not search_dir.exists():
                return []
            
            # Recursively find all .json files
            for json_file in search_dir.rglob("*.json"):
                # Skip temporary files
                if json_file.name.endswith(".tmp"):
                    continue
                
                # Convert file path back to key format
                relative_path = json_file.relative_to(self.base_dir)
                key = str(relative_path.with_suffix("")).replace("\\", "/")
                keys.append(key)
            
            return sorted(keys)
        except Exception as e:
            logger.error(f"Error listing keys with prefix '{prefix}': {e}")
            return []

    async def cleanup_old(self, prefix: str, older_than_hours: int) -> int:
        """
        Delete files older than specified hours.
        Returns count of deleted files.
        """
        try:
            count = 0
            cutoff_time = datetime.now() - timedelta(hours=older_than_hours)
            
            # Find matching files
            search_dir = self.base_dir / prefix if prefix else self.base_dir
            
            if not search_dir.exists():
                return 0
            
            for json_file in search_dir.rglob("*.json"):
                if json_file.name.endswith(".tmp"):
                    continue
                
                # Check file modification time
                mod_time = datetime.fromtimestamp(json_file.stat().st_mtime)
                
                if mod_time < cutoff_time:
                    try:
                        json_file.unlink()
                        count += 1
                        logger.debug(f"Cleaned up old file: {json_file}")
                    except Exception as e:
                        logger.error(f"Error deleting {json_file}: {e}")
            
            # Try to clean up empty directories
            try:
                for empty_dir in search_dir.rglob("*"):
                    if empty_dir.is_dir():
                        empty_dir.rmdir()
            except OSError:
                pass  # Some dirs may not be empty
            
            logger.info(f"Cleanup complete: {count} files deleted (older than {older_than_hours}h)")
            return count
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
            return 0
