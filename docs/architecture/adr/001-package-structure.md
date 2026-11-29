# ADR-001 — Single package with enforced layering

**Status:** Accepted
**Date:** 2026-11-30
**Decides:** A-01
**Forecloses:** independent scaling of adapters; per-component deployment

## Context

SPEC §4.3 requires a shared Research Controller with separate Retrieval Adapters
per environment. That is a conceptual layering. The question is whether it becomes
a package boundary, a process boundary, or a convention.

Criteria from the register:

1. Does it make C-4 (B9/B11 sharing one loop) natural or awkward?
2. Does it enforce the §4.3 adapter boundary, or only document it?
3. Can evaluation import the controller without importing an adapter?
4. Build effort against a six-week Phase 1.

## Decision

**One installable package, `evidence_rag`, with four internal layers enforced by
a test rather than by packaging.**

```
evidence_rag/
├── core/          # controller, agent loop, budget, record writing
├── adapters/      # retrieval adapters + retriever/reranker implementations
├── evaluation/    # metrics, statistical procedures, judge pass
└── runner/        # experiment execution, resumption, caching
```

Layering rule: `core` imports nothing from `adapters` or `runner`; `evaluation`
imports from `core` only; `runner` may import all three. Enforced by a test that
walks `evidence_rag/core/**.py` and asserts no import of `evidence_rag.adapters`
or `evidence_rag.runner`.

## Why not the alternatives

**Layered distributions** (separate installable packages): satisfies criterion 2
more strongly, but during Phase 1 there is exactly one consumer of everything.
Packaging overhead is real and the boundary it buys is obtainable with a
40-line import test.

**Services:** criterion 4 kills it. There is no scale requirement — one machine,
one process, 17.6 GB free.

**Single flat package with no layering:** fails criterion 3 outright, and
SPEC §15 Task 4 explicitly requires that no benchmark be hardcoded into the
pipeline.

## Consequences

**Positive.** Criterion 3 is satisfied structurally: `evaluation` cannot import a
dataset adapter, so a benchmark-specific metric cannot be written by accident.

**Negative.** The layering is a convention plus a test, not a language feature. A
determined contributor can cross it. Accepted: the test fails loudly, which is
enough for a project this size.

**Foreclosed.** Splitting into services later would require reworking the
controller/adapter boundary into an RPC interface. That is a real cost and it is
accepted because Phase 1 has no distributed requirement and A-09 defers the
second environment anyway.

## Note on the naming

The package directory is `evidence_rag/` per D-002's deferral of the code tree;
nothing is created yet. This ADR fixes the shape so that the tree, when created
in Week 1, is created once.
