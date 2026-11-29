# ADR-002 — The retriever returns scored docids, not text

**Status:** Accepted
**Date:** 2026-11-30
**Decides:** A-02, and Q-05 (reranking as a retrieval call)
**Forecloses:** a retriever that owns prompt assembly

## Context

The interface must serve B1 (BM25), B2 (dense), B3 (hybrid + rerank), and every
condition's retrieval, while producing the fields
`schemas/per_query_result.json` records: `query_issued`, `returned_docids`,
`top_k`, `action_type`.

The register's three options were bare docids, scored docids, or full documents
(metadata + text). Criterion 3 asked whether returning text commits the project
to a chunking granularity before A-03 decides it.

## Decision

**The retriever returns scored docids. Text is fetched separately from a
document store.**

```
Retriever.search(query: str, k: int) -> list[ScoredDocid]
    ScoredDocid = (docid: str, score: float)

DocumentStore.fetch(docids: list[str]) -> list[Document]
    Document = (docid: str, text: str, metadata: SourceMetadata)
```

**Reranking is not a retrieval call.** It is a second stage over one call's
output and is accounted inside the retrieval event:

```
RetrievalEvent = (query_issued, retrieved: list[ScoredDocid],
                  reranked: list[ScoredDocid] | None, top_k)
```

`retrieval_calls_used` counts `RetrievalEvent`s, not stages.

## Why

**Criterion 3 settles the scored-versus-documents question.** Returning text
forces the retriever to own the document store and therefore the granularity.
Splitting them means A-03 can change from document-level to chunk-level by
swapping the store, without touching any retriever — and A-03's answer is
exactly the thing most likely to change after the Week 2 audit.

**Criterion 1 settles scores.** B3 reranks, and reranking needs a first-stage
score to fuse. A bare-docid interface makes B3 a special case, which is the
"special case" criterion 1 asks about.

**Q-05** is decided here rather than left open because it determines the shape of
`RetrievalEvent`. The reasoning in `task_specification.md` §"Budget semantics" —
reranking operates on already-retrieved documents — is sound and is adopted.

## Consequences

**Positive.** The document store is a separate, swappable component, which is
what makes ADR-003's fallback path possible. Retriever implementations are
trivial to write and to test against a fixture store.

**Negative.** Two round trips through the interface where one would do. At
100,195 documents and 16 cores this is not measurable.

**Negative, and real.** Text retrieval becomes a separate step that can be
forgotten. A condition that retrieves and never calls `fetch` has
`evidence_text_used: false` — which the schema records, and which
`docs/architecture/open_questions.md` Q-04 flagged as the truncation problem.
The interface makes that failure visible, which is better than making it
impossible.

**Foreclosed.** A retriever that wants to do its own prompt assembly — some
naive-RAG implementations fuse retrieval and generation. Those are expressible
as a condition on top of the interface, not as a retriever.
