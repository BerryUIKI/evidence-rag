"""Core data types shared across adapters.

These are the two structures ADR-002 fixes: a retriever returns scored docids,
and a separate document store maps docids to text. Neither knows whether the
corpus is a web crawl or a folder of PDFs (ADR-009).
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class ScoredDocid:
    """One retrieval hit. `score` is higher-is-better, normalised by the adapter."""

    docid: str
    score: float


@dataclass(frozen=True, slots=True)
class Document:
    """A retrievable unit. At Phase 1 granularity a document is the unit (ADR-003)."""

    docid: str
    text: str
    url: str | None = None
    metadata: dict[str, str] = field(default_factory=dict)
