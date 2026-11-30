# Research gap matrix

**Purpose.** Establish, cell by cell, which of ESAR's five claimed capabilities
already exist in the literature. This is the evidence for Gate 1 and the input
to `publication/contribution_boundary.md`.

**Status.** Skeleton. Every cell marked `unread` is waiting on a paper review.
**No cell may be filled with `partial` or `yes` on the basis of an abstract,
a second-hand description, or plausibility.**

## Legend

| Value | Meaning |
|---|---|
| `yes(§)` | The paper implements this capability; the section is cited |
| `partial` | Implemented in a limited form, or in a form that differs materially — the difference is described in the notes column |
| `no` | The paper addresses the problem and does not implement this |
| `unread` | Not established. Neither yes nor no |
| `unknown` | Not establishable from available material |

The distinction between `unread` and `unknown` matters: `unread` is a task,
`unknown` is a closed door.

## Columns

| Column | What it asks | Where ESAR claims it |
|---|---|---|
| **Evidence tracking** | Does the method maintain anything across retrieval rounds beyond the raw retrieved text? | §3.1.B |
| **Gap detection** | Does it identify what is missing, as opposed to what has been found? | §3.1.C |
| **Retrieval planning** | Does the current state determine what to retrieve next? | §3.1.D |
| **Adaptive stopping** | Is termination decided from a signal, rather than a fixed round count? | §3.1.E |
| **Decision timing** | Post-retrieval context control, or pre-retrieval action selection? | — (the axis that distinguishes TACER) |
| **Budget awareness** | Is retrieval cost tracked or bounded, and does it affect decisions? | §3.1.E, H3′ |

## Matrix

| Method | Evidence tracking | Gap detection | Retrieval planning | Adaptive stopping | Decision timing | Budget awareness |
|---|---|---|---|---|---|---|
| **RAPTOR** | unread | unread | unread | unread | unread | unread |
| **Self-RAG** | unread | unread | unread | unread | unread | unread |
| **GraphRAG** | unread | unread | unread | unread | unread | unread |
| **IRCoT** | unread | unread | unread | unread | unread | unread |
| **TACER** | `partial` — a lexical query-coverage signal over the retrieved candidates; nothing persists beyond the candidate list | `partial` — detects *insufficiency* of query coverage; **cannot detect evidence that retrieval never found** | `no` — one retrieval; all methods share the same top-10 candidate list (§3.1) | `partial` — one fallback on weak-answer signals, not retrieval termination | **post-retrieval** | `yes` — provider-reported tokens, both passes counted |
| **SC-RAG** | `unknown` | `unknown` | `unknown` | `unknown` | `unknown` | `unknown` |
| **ESAR (target)** | `yes` (§3.1.B) | `yes` (§3.1.C) | `yes` (§3.1.D) | `yes` (§3.1.E) | **pre-retrieval** | `yes` |

## Notes on the filled cells

### TACER — now read in full (2026-11-30)

The row is filled from the paper's text, not its abstract. Details in
`notes/tacer.md`.

**Retrieval planning: `no`.** This is the entry that carries the boundary, and it
is no longer an inference. §3.1: "All methods in a retrieval condition share the
same candidate list; only the context policy changes." §7: TACER "cannot recover
evidence that retrieval never found."

**Gap detection: `partial`, in a way that matters.** TACER detects *insufficiency*
— whether the retrieved candidates cover the query lexically. It does not and
cannot detect *absence* — evidence the retriever never returned. ESAR's gap
detection is aimed at the second, and the distinction is checkable against
TACER's own limitations section rather than being a claim about internals.

**A finding worth recording separately:** the paper's central negative result is
that "retrieval-score concentration is not a reliable proxy for answer-level
evidence sufficiency" and that adapting k alone under-selects evidence "especially
for distributed and multi-hop tasks". That is independent evidence that the
problem ESAR targets is real. It is not evidence that ESAR solves it.

### SC-RAG

`unknown` across the row by decision, not by omission. See DECISIONS D-001.
Filling any cell would require inference from a title, which the project has
ruled out.

### What the completed TACER row does to the boundary

The previous framing — "the difference is timing and action space, not signal" —
survives, but it is no longer the *strongest* statement available. The strongest
is: **TACER cannot introduce evidence that retrieval did not return; ESAR can.**
That is a difference in what the system can do at all, and a reader can verify it
against the paper's limitations section in one paragraph.

## What would make this matrix uncomfortable

Recorded in advance, so that the answer is not negotiated later:

- **If any readable method has `yes` on Gap detection and `yes` on Retrieval
  planning**, the contribution narrows to "the combination, plus budget-aware
  stopping", which is a much weaker claim than the current framing and would
  require the contribution statement to be rewritten.
- **If any readable method has `yes` on adaptive stopping with a budget signal**,
  H3′ loses its distinctiveness and the budget-aware stopping policy becomes an
  engineering refinement rather than a contribution.
- ~~**If TACER turns out to issue new queries**, the timing axis in the boundary
  collapses and the only remaining difference is the action space.~~
  **Resolved 2026-11-30:** TACER does not issue new queries. Read in full;
  §3.1 and §7 state it explicitly. The timing/action-space axis holds, and the
  boundary is now *stronger* than it was — see below.

None of these outcomes invalidates the experiment — the experiment tests
whether structure helps against B9 regardless — but each changes what the paper
can claim, and the claim is the thing that has to be written last.

## Matrix status

**1 of 8 rows filled** (TACER, read in full). 6 are `unread` and 1 is `unknown`
by decision. The matrix cannot support a Gate 1 argument in its current state:
one row is not a comparison matrix.

Next: IRCoT and Self-RAG are the two closest baselines; GraphRAG settles the
"structured representation" ambiguity. RAPTOR is lowest priority — it is a local
retrieval comparison with no Phase 1 consumer.

## Reading order

TACER first (highest priority per SPEC §6.1), then IRCoT and Self-RAG (the two
closest baselines), then GraphRAG (the "structured representation" ambiguity),
then RAPTOR and AgenticRAGTracer. SC-RAG never.

## Effect on this project

Each `partial` or `yes` discovered in a readable paper is a candidate boundary
revision, and `publication/contribution_boundary.md` must be updated in the
same pass rather than afterwards.
