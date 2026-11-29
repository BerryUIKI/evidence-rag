# ADR-009 — External environment only in Phase 1; the interface stays environment-agnostic

**Status:** Accepted
**Date:** 2026-11-30
**Decides:** A-09
**Deviation from:** SPEC §4, §13 as literally written

## Context

SPEC §4 requires two environments — a local fixed corpus and an external fixed
corpus — behind a shared controller. SPEC §13's tree lists six dataset
directories.

**Phase 1's two benchmarks are both external fixed corpora.** BrowseComp-Plus is
a 100,195-document web corpus; MuSiQue is a paragraph set. Neither is a local
research document collection in the §4.1 sense (papers, PDFs, internal documents).

The register asked whether the local environment gets built in Phase 1.

## Decision

**Build the external environment. Do not build the local one. Keep the ADR-002
interface environment-agnostic.**

The adapter interface makes no assumption that distinguishes the two:

- A retriever takes a query and returns scored docids (ADR-002).
- A document store maps docids to text and metadata (ADR-003).
- Neither knows whether the corpus is a web crawl or a folder of PDFs.

A local adapter, when needed, is a second document store plus an ingestion step.
It is not a second architecture.

## Why not build both

Criterion 1: no Phase 1 experiment requires the local environment. Building it
would produce an adapter with no consumer and no test — the kind of code that
rots before it is used.

Criterion 3: H4 (cross-environment generalization) is explicitly **not tested in
Phase 1** (SPEC §2.3, `hypotheses.md`). Building for an experiment that will not
run is building for a guess.

## Why not collapse to one adapter

Criterion 2: if the adapter interface assumes a single flat corpus, a local
multi-document collection may not fit later. The mitigation is not to build the
local adapter but to **state the assumption the interface is allowed to make**:

| Permitted assumption | Why |
|---|---|
| The corpus is fixed for the duration of a run | True of both environments |
| Documents have stable ids | True of both; PDF ingestion must mint them |
| Documents have text and optional metadata | True of both |
| A document is retrievable as a unit | **Not** true of a large PDF corpus; chunking is the Phase 2 problem |

The last row is the one that will bite. A local research corpus of 200-page
reports will need chunk-level retrieval, and ADR-003 deliberately chose
document-level. **Recorded here as a known future conflict**, not solved now.

## The specification discrepancy, stated

SPEC §4 describes a two-environment system and §13's tree lists six dataset
directories, while Phase 1's own gates need two benchmarks. Both cannot be
satisfied in six weeks without dropping something.

This ADR chooses the gates. The alternative — building for §4's full scope — would
trade a Gate 3 pass for an untested adapter.

Recorded in `DECISIONS.md` as a deviation from the spec rather than as an
interpretation of it.

## Consequences

**Positive.** Phase 1 scope matches Phase 1 gates.

**Positive.** When the local environment is built, it is built with a real
consumer in hand.

**Negative.** SPEC §4.3's diagram describes a shape the code will not have for
several months. Anyone reading the spec against the repository will find a
discrepancy, and the ADR is the answer.

**Negative.** The first local-adapter task will expose the document/chunk conflict
above. It is cheaper to face it then, with a working external pipeline, than now.

**Foreclosed.** Nothing structurally. This is the most reversible decision in the
register.
