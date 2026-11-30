# Architecture review — record

**Date:** 2026-11-30
**Reviews:** `docs/architecture/decision_register.md` A-01 … A-10
**Status:** decisions taken; recorded as ADRs in `docs/architecture/adr/`

---

## Environmental facts

Collected before the review, because three of the ten decisions turn on them and
none of the register's criteria can be applied without them.

| Fact | Value | Which decisions it constrains |
|---|---|---|
| CPU | Intel, 16 logical cores | A-03, A-08 |
| RAM | 31.8 GB total, **17.6 GB currently free** | A-03 |
| GPU | RTX 4060 Ti, **16 GB VRAM** | A-02, A-03 |
| Disk | D: 168 GB free; C: 591 GB free | A-03 |
| Python | **3.14.8 only**; `py -0` lists no other version | A-02, A-03 |
| torch | **not installed**, and 3.14 wheels are not guaranteed | A-02, A-03 |
| sqlite | 3.50.4, **FTS5 compiled in** | A-02 |
| numpy / scipy | 2.5.4 / 1.18.1 | A-08 |

### Cost model

One source of truth for every cost statement below. Claude Opus 5.5 at
**$4 / $20 per MTok**, cache reads $0.20/MTok, 1M context, 128K max output.

| Run | Condition-queries | Input | Output | Cost |
|---|---|---|---|---|
| Week 2 calibration (150 × 2 benchmarks, B1+B3) | 600 | 7.2M | 0.24M | **$34** |
| Week 5 pilot (150 × 2, four `bcp-core` conditions) | 1,200 | 14.4M | 0.48M | **$67** |
| Full BCP test + MuSiQue dev (3,230 queries, 4 conditions) | 12,920 | 155M | 5.2M | **$724** |
| The same with 3 repeats on the agent conditions only | 38,760 | 465M | 15.5M | **$2,171** |

Assumes ~12K input tokens per condition-query (four retrieved documents plus
prompt) and ~400 output tokens. The judgement pass is excluded and is priced
separately in A-07 — it is the second-largest line item and the one most likely
to be forgotten.

**The cost is not the binding constraint.** $67 for the pilot and under $1K for
the full run are affordable. The binding constraints are the Python 3.14
situation and the 17.6 GB of free RAM.

### The Python 3.14 problem, stated plainly

This is the most consequential environmental fact and it is not in the
decision register at all.

- Dense retrieval needs an embedding model. The obvious route is
  `sentence-transformers`, which needs `torch`.
- `torch` is not installed, and CPython 3.14 is recent enough that wheel
  availability is not guaranteed.
- There is no second Python on this machine (`py -0` lists only 3.14).

**If torch cannot be installed on 3.14, then B2 (dense retrieval) cannot be
implemented as specified**, and B2 is a prerequisite for B3, B4, B5, B9, B10 and
B11 — i.e. nearly the whole baseline ladder.

This is a Gate 3a risk discovered at architecture-review time, which is exactly
when it should be. It shapes A-02 and A-03 below.

---

## Review method

For each decision: apply the register's own criteria, state the choice, state
what it forecloses. Where the criteria do not settle the question, the remaining
ambiguity is named rather than papered over.

The register forbade recommendations from the brief. This document reverses that
deliberately — a brief that lists options and a review that chooses among them
are the two halves of the same job, and only the second one is a decision.

---

## Outcomes at a glance

| ID | Decision | ADR | Confidence |
|---|---|---|---|
| A-01 | Single package, layered modules | [ADR-001](adr/001-package-structure.md) | high |
| A-02 | Retriever interface returns scored docids, not text | [ADR-002](adr/002-retriever-interface.md) | high |
| A-03 | Document-level, SQLite-backed, BM25 first | [ADR-003](adr/003-index-storage.md) | medium |
| A-04 | Thin client with a content-addressed response cache | [ADR-004](adr/004-llm-interface.md) | high |
| A-05 | One loop, memory as a strategy, capabilities as declared sets | [ADR-005](adr/005-agent-loop.md) | high |
| A-06 | Budget enforced in the loop, asserted in the retriever | [ADR-006](adr/006-budget-enforcement.md) | high |
| A-07 | Separate judge pass, cached by (record, judge) | [ADR-007](adr/007-evaluation-pipeline.md) | high |
| A-08 | Append-only JSONL runner, resumable by key | [ADR-008](adr/008-runner.md) | high |
| A-09 | External environment only in Phase 1; interface stays environment-agnostic | [ADR-009](adr/009-environments.md) | medium |
| A-10 | Repeats permitted; aggregation rule added to the protocol | [ADR-010](adr/010-determinism.md) | medium |

---

## What changed because of the review

Three things that were open in the planning layer are now closed, and two that
were closed have been reopened by evidence.

**Closed:**

- Q-01 (coverage naming) — resolved by ADR-005's requirement that the memory
  strategy interface expose `self_assessed_coverage` and nothing called
  `coverage`. The evaluation metric is computed downstream from docids and never
  enters the loop.
- Q-05 (reranking as a retrieval call) — resolved in ADR-002: reranking is not a
  retrieval call, it is a second stage over the same call's output, and its cost
  is accounted in the retrieval event rather than the call counter.
- Q-07 (non-inferiority margin) — still a research decision, but ADR-010 gives it
  a home: it is a pre-registration field, and `mde_protocol.md` must consume it.

**Reopened by evidence:**

- **A-10's determinism assumption.** The decision register's criterion 3 noted
  that repeats may be necessary and that neither the schema nor the protocol
  supports them. The cost model above shows repeats are affordable ($2.2K for
  three). ADR-010 therefore adopts repeats for agent conditions and adds the
  aggregation rule that was missing — which means **`invariants.md` INV-13
  ("one record per (query, condition)") is wrong as written** and is amended
  there.
- **B2's feasibility.** Not a decision-register item, but the review's largest
  finding: the dense-retrieval baseline may not be buildable on this machine.
  ADR-003 sets up a fallback path so the project is not blocked, and the
  fallback is recorded as a deviation rather than quietly substituted.

---

## What this review did not decide

| Question | Why not |
|---|---|
| Q-02: where dedup happens for non-B10 conditions | It is a research-design question, not an architecture one. ADR-005 specifies the *mechanism* by which it can be configured; which setting the experiment uses is a `DECISIONS.md` call at Week 3. |
| Q-06: scratchpad size-matching | Same. ADR-005 exposes the size as a config field; the value is a research parameter. |
| Q-08: stopping correctness | It is analysis, not architecture. Nothing in the system needs to change to support a manual label. |
| A-03's embedding model choice | Depends on resolving the torch question, which needs a hands-on attempt, not a meeting. Recorded in ADR-003 as the first task of Week 1 implementation. |

---

## The one thing to do before any other implementation work

> **Done 2026-11-30. Result: it installs.** `torch 2.15.0+cpu` has a Python 3.14
> Windows wheel; `sentence-transformers` and the full embedding stack work; an
> end-to-end encode runs at 40–43 docs/s (a 100K index in ~40 minutes). B2 exists
> and ADR-003's fallback branches are not needed.
>
> Two caveats recorded in D-011: the wheel is **CPU-only**, and
> `all-MiniLM-L6-v2` **truncates at 256 tokens**, which is about one-third of a
> 300-word document. The second is the one that matters — a dense index built on
> truncated documents would silently mean something different from what the
> experiment claims to measure.

The original statement of the risk, kept because it explains why this was the
first thing tried rather than the last:

Attempt `pip install torch` on Python 3.14. It is a five-minute check that
decides whether B2 exists. If it fails, the options are: install a second Python
(3.12) via `py`, or accept B1/B3-without-dense as the retrieval floor and record
the deviation. ADR-003 is written so that neither option requires redoing the
interface.
