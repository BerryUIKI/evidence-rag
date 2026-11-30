"""LLM client with a content-addressed cache (ADR-004).

The cache key is
    sha256(model_version || prompt || canonical(params) || canonical(tool_set))

`model_version` is the concrete id from the config, never an alias, and it is in
the key — that is what closes ADR-004's criterion 1: a cache hit implies the same
model produced it, so a cached response cannot silently come from a different
one.

**No credentials are configured on this machine.** The client is written to fail
loudly rather than degrade: `available()` returns False and `call()` raises with
an actionable message. A silent fallback to some local stub would produce records
that look real and are not, which is worse than no records.
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from dataclasses import dataclass
from pathlib import Path


def cache_key(model_version: str, prompt: str, params: dict, tools: list[str]) -> str:
    h = hashlib.sha256()
    h.update(model_version.encode())
    h.update(b"\x00")
    h.update(prompt.encode())
    h.update(b"\x00")
    h.update(json.dumps(params, sort_keys=True).encode())
    h.update(b"\x00")
    h.update(json.dumps(sorted(tools)).encode())
    return h.hexdigest()


@dataclass
class ChatResponse:
    text: str
    input_tokens: int
    output_tokens: int
    cached: bool


class LLMClient:
    def __init__(
        self,
        model_version: str = "claude-opus-5-5",
        params: dict | None = None,
        cache_path: str = "C:/tmp/llm_cache.sqlite",
    ) -> None:
        self.model_version = model_version
        self.params = params or {"effort": "medium", "max_output_tokens": 1024}
        self.cache_path = Path(cache_path)
        self._client = None

    # ---- availability ----------------------------------------------------

    def available(self) -> bool:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            return False
        try:
            import anthropic  # noqa: F401
        except ImportError:
            return False
        return True

    def _require(self):
        if self._client is not None:
            return self._client
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. The pilot needs real model calls: "
                "the paired variance it measures is between conditions, and a "
                "stub would produce a variance of exactly zero, which would "
                "falsely certify the design. Set the key, or do not run."
            )
        import anthropic

        self._client = anthropic.Anthropic()
        return self._client

    # ---- cache -----------------------------------------------------------

    def _cache(self) -> sqlite3.Connection:
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(self.cache_path)
        db.execute(
            "CREATE TABLE IF NOT EXISTS resp ("
            "key TEXT PRIMARY KEY, text TEXT, input_tokens INT, output_tokens INT)"
        )
        db.commit()
        return db

    # ---- call ------------------------------------------------------------

    def call(self, prompt: str, tools: list[str] | None = None,
             max_tokens: int | None = None) -> ChatResponse:
        tools = tools or []
        key = cache_key(self.model_version, prompt, self.params, tools)

        db = self._cache()
        row = db.execute(
            "SELECT text, input_tokens, output_tokens FROM resp WHERE key = ?", (key,)
        ).fetchone()
        if row:
            db.close()
            return ChatResponse(row[0], row[1], row[2], cached=True)

        client = self._require()
        message = client.messages.create(
            model=self.model_version,
            max_tokens=max_tokens or self.params.get("max_output_tokens", 1024),
            output_config={"effort": self.params.get("effort", "medium")},
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(
            block.text for block in message.content if getattr(block, "type", "") == "text"
        )
        usage = message.usage
        db.execute(
            "INSERT OR REPLACE INTO resp(key, text, input_tokens, output_tokens) "
            "VALUES (?, ?, ?, ?)",
            (key, text, usage.input_tokens, usage.output_tokens),
        )
        db.commit()
        db.close()
        return ChatResponse(text, usage.input_tokens, usage.output_tokens, cached=False)

    def cache_entries(self) -> int:
        if not self.cache_path.exists():
            return 0
        return self._cache().execute("SELECT COUNT(*) FROM resp").fetchone()[0]
