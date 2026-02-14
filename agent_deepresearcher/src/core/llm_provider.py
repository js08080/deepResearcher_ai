"""LLM Provider abstraction and OpenRouter implementation.

This module provides a minimal, robust LLM provider used by the
application. It is written defensively so the server can start even when
some optional runtime packages are missing.
"""

import asyncio
import json
import logging
from typing import Optional, Dict, Any, List, AsyncGenerator

import httpx
try:
    import tiktoken
except Exception:
    tiktoken = None  # optional dependency

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
)

from src.core.settings import get_settings

logger = logging.getLogger(__name__)


class LLMProvider:
    """Abstract interface for LLM providers."""

    async def query(self, *args, **kwargs) -> Dict[str, Any]:
        raise NotImplementedError

    async def stream_query(self, *args, **kwargs) -> AsyncGenerator[Dict[str, Any], None]:
        raise NotImplementedError

    def count_tokens(self, text: str, model: str) -> int:
        raise NotImplementedError

    def get_token_stats(self) -> Dict[str, Any]:
        raise NotImplementedError


class OpenRouterProvider(LLMProvider):
    """Simple OpenRouter-compatible provider used by DeepResearcher."""

    def __init__(self):
        settings = get_settings()
        self.api_key = settings.openrouter_api_key
        self.base_url = settings.openrouter_base_url
        self.primary_model = settings.primary_model
        self.max_tokens_response = settings.max_tokens_response
        self.max_tokens_context = settings.max_tokens_context

        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        self._encodings: Dict[str, Any] = {}
        self._token_stats = {
            "total_input_tokens": 0,
            "total_output_tokens": 0,
            "total_requests": 0,
            "total_errors": 0,
        }

    def _get_encoding(self, model: str):
        if tiktoken is None:
            return None
        if model in self._encodings:
            return self._encodings[model]
        try:
            if "gpt-4" in model:
                enc = tiktoken.encoding_for_model("gpt-4")
            elif "gpt-3.5" in model:
                enc = tiktoken.encoding_for_model("gpt-3.5-turbo")
            else:
                enc = tiktoken.get_encoding("cl100k_base")
            self._encodings[model] = enc
            return enc
        except Exception:
            return None

    def count_tokens(self, text: str, model: str) -> int:
        enc = self._get_encoding(model)
        if enc is not None:
            try:
                return len(enc.encode(text))
            except Exception:
                pass
        return max(1, len(text) // 4)

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=60),
        retry=retry_if_exception_type((httpx.HTTPError, asyncio.TimeoutError)),
        before_sleep=before_sleep_log(logger, logging.WARNING),
    )
    async def query(self, messages: List[Dict[str, str]], tools: Optional[List[Dict[str, Any]]] = None, model: Optional[str] = None, temperature: float = 0.7, max_tokens: Optional[int] = None) -> Dict[str, Any]:
        if model is None:
            model = self.primary_model
        if max_tokens is None:
            max_tokens = self.max_tokens_response

        input_text = "\n".join(m.get("content", "") for m in messages)
        input_tokens = self.count_tokens(input_text, model)
        self._token_stats["total_input_tokens"] += input_tokens

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if tools:
            payload["tools"] = tools

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(f"{self.base_url}/chat/completions", headers=self.headers, json=payload)
            resp.raise_for_status()
            result = resp.json()

        if isinstance(result, dict) and "usage" in result:
            out_tokens = result.get("usage", {}).get("completion_tokens", 0)
            self._token_stats["total_output_tokens"] += out_tokens

        self._token_stats["total_requests"] += 1
        return result

    async def stream_query(self, messages: List[Dict[str, str]], model: Optional[str] = None, temperature: float = 0.7, max_tokens: Optional[int] = None) -> AsyncGenerator[Dict[str, Any], None]:
        if model is None:
            model = self.primary_model
        if max_tokens is None:
            max_tokens = self.max_tokens_response

        payload = {"model": model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens, "stream": True}
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream("POST", f"{self.base_url}/chat/completions", headers=self.headers, json=payload) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    if line.startswith("data: "):
                        data_str = line[6:]
                        if data_str == "[DONE]":
                            break
                        try:
                            yield json.loads(data_str)
                        except Exception:
                            continue

    def get_token_stats(self) -> Dict[str, Any]:
        total_req = max(1, self._token_stats.get("total_requests", 0))
        avg = self._token_stats.get("total_input_tokens", 0) / total_req
        return {
            **self._token_stats,
            "average_tokens_per_request": avg,
            "estimated_cost_usd": self._estimate_cost(),
        }

    def _estimate_cost(self) -> float:
        input_cost = (self._token_stats.get("total_input_tokens", 0) / 1000) * 0.03
        output_cost = (self._token_stats.get("total_output_tokens", 0) / 1000) * 0.06
        return round(input_cost + output_cost, 4)

    def reset_stats(self) -> None:
        self._token_stats = {"total_errors": 0, "total_requests": 0, "total_output_tokens": 0, "total_input_tokens": 0}


__all__ = ["LLMProvider", "OpenRouterProvider"]
