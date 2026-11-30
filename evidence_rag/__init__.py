"""Evidence-RAG: research RAG system for evidence-driven adaptive retrieval.

Package layout fixed by ADR-001:

    core/        controller, agent loop, budget, record writing
    adapters/    retrieval adapters and retriever/reranker implementations
    evaluation/  metrics, statistical procedures, judge pass
    runner/      experiment execution, resumption, caching

Layering rule (ADR-001): `core` imports nothing from `adapters` or `runner`;
`evaluation` imports from `core` only; `runner` may import all three.

Phase 1 currently contains only the minimal vertical slice needed for the
Week 2 calibration: a document store, a BM25 retriever, and the script that
measures endpoint headroom. There is no controller and no agent loop yet —
SPEC section 14.3 forbids building those before Gate 4.
"""

__version__ = "0.1.0"
