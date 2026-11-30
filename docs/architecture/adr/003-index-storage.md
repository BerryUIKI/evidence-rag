# ADR-003 — Document-level storage, SQLite-backed, BM25 first

**Status:** Accepted
**Date:** 2026-11-30
**Decides:** A-03
**Depends on:** the unresolved torch question (below)
**Forecloses:** an in-memory vector index as the primary store

## Context

100,195 BrowseComp-Plus documents, 2.78 GB of text. Constraints from the
environment:

| Resource | Available |
|---|---|
| RAM | 31.8 GB total, **17.6 GB free** |
| GPU | RTX 4060 Ti, 16 GB VRAM |
| Disk | D: 168 GB free |
| Python | **3.14.8 only** |
| torch | **not installed; 3.14 wheels not guaranteed** |
| sqlite | 3.50.4 with **FTS5** |

The retrieval unit is the document: `schemas/per_query_result.json` records
`docid`, and `gold_relative_coverage` is a document-level intersection.

## The blocking uncertainty — RESOLVED 2026-11-30

> **Outcome: torch installs on Python 3.14 and the embedding stack works.**
> `torch 2.15.0+cpu` has a `cp314-cp314-win_amd64` wheel; `sentence-transformers`
> 6.3.0 and `transformers` 5.24.1 install on top of it with no compile step, and an
> end-to-end encode runs. **Part 2's branch 1 succeeded**; branches 2 and 3 are not
> needed and B2 exists.
>
> Two findings from the test change the detail below:
>
> **The wheel is CPU-only.** `torch.cuda.is_available()` is `False`. Measured
> throughput is 40–43 docs/s, so a 100,195-document index builds in about
> **40 minutes**. Fine for a one-off build; do not assume GPU for anything else.
>
> **`all-MiniLM-L6-v2` truncates at 256 tokens.** A 300-word document is ~302
> tokens, so the default model discards most of each real document. That is a
> deliberate choice to record, not a default to inherit — see `DECISIONS.md`
> D-011 for the three options and which applies when.
>
> The reasoning below is preserved as written, because the review had to weigh it
> without knowing the answer.

---

## The blocking uncertainty, as it stood at review time

`sentence-transformers` needs `torch`. There is no second Python on this machine.
**If torch cannot be installed, B2 — dense retrieval — cannot exist as
specified**, and B2 is a prerequisite for B3, B4, B5 and every agent condition.

This is the review's largest finding and it is not solvable by a meeting. It is
solvable in five minutes by trying the install, and that attempt is the first
task of Week 1 implementation.

## Decision

**Two-part, so that the dense question does not block everything else.**

### Part 1 — Storage and BM25, unconditionally

- **Documents stored in SQLite**, one row per document: `docid`, `text`, `url`,
  `title`, plus a JSON `metadata` column for anything else.
- **BM25 via FTS5**, which is compiled in and needs no dependency.
- **Document-level only.** No chunking. The `terminology.md` note that an
  "evidence item" currently means a document stands.

This half has no dependency that is not already installed, and it delivers B1 and
the Week 2 calibration for the BM25 arm.

### Part 2 — Dense, conditional on torch

Attempt in this order, stopping at the first that works:

1. `pip install torch` on 3.14, then `sentence-transformers`.
2. Install CPython 3.12 alongside via `py` (the launcher exists; only 3.14 is
   registered) and run the embedding stack in a 3.12 virtualenv, keeping the
   project itself on 3.14. The embedding step is then an out-of-process index
   builder — which ADR-002 already permits, because vectors are just another
   `ScoredDocid` source.
3. If neither works: **B2 becomes a recorded deviation.** B3 degrades to
   hybrid-without-dense or to BM25-plus-reranker, and the deviation is recorded
   in `DECISIONS.md` with what it costs — specifically that the comparison
   against published BrowseComp-Plus numbers (whose best retriever is dense)
   is weakened.

### Part 3 — Vectors, if Part 2 succeeds

- Store embeddings in SQLite as a `BLOB` column, 768 float32 per document.
- **Size: 100,195 × 768 × 4 B ≈ 308 MB.** Fits on disk comfortably and, at
  ~0.3 GB, fits in RAM alongside everything else.
- Exact search over 100K × 768 is ~77M multiply-adds per query — sub-100ms with
  numpy on 16 cores. **An ANN index is not needed at this scale** and adds a
  dependency for no benefit.

## Why not faiss / an in-memory vector store

At 100K vectors, brute-force numpy beats an ANN index on build time and matches
it on query latency. Adding faiss or chroma buys nothing and creates a second
store that can disagree with SQLite.

## Why not chunking

Chunking improves retrieval quality and would be the right choice for a product.
It breaks the document-level gold intersection that the primary endpoint is
defined on, and reconciling chunk hits to document hits requires a max-over-chunks
rule that is itself a research choice. Deferring is the correct call for Phase 1;
`terminology.md` records what would have to change if it is revisited.

## Consequences

**Positive.** BM25 and the whole evaluation pipeline are unblocked by the torch
question. The corpus fits in RAM with room to spare, so the Week 2 calibration can
sweep K ∈ {5,10,20,50,100} without an index rebuild per K.

**Negative.** If Part 2 needs option 2, the project has two Pythons and an
out-of-process index builder. Ugly, and cheaper than not having B2.

**Foreclosed.** A vector database of any kind. If the corpus grows past a few
million documents in Phase 2, this decision is revisited — the interface
(ADR-002) means only the store changes.
