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
| **TACER** | `partial` (coverage signal over the retrieved set — abstract only) | `partial` (coverage signal; whether it detects *missing* evidence, or only *sufficient* evidence, is unverified) | `no` (context routing, not query issuance — unverified; see `notes/tacer.md` §7) | `partial` (bounds context expenditure, not retrieval termination) | **post-retrieval** | `yes` (prompt tokens are the objective) |
| **SC-RAG** | `unknown` | `unknown` | `unknown` | `unknown` | `unknown` | `unknown` |
| **ESAR (target)** | `yes` (§3.1.B) | `yes` (§3.1.C) | `yes` (§3.1.D) | `yes` (§3.1.E) | **pre-retrieval** | `yes` |

## Notes on the filled cells

**TACER** is the only row with content, because it is the only near-neighbour
whose mechanism is documented in reachable material. Three observations:

1. Its evidence tracking is real but narrow — a coverage signal over an
   already-retrieved set, not a persistent structure.
2. Whether it detects *absence* or only *sufficiency* is the pivotal unverified
   question. Gap detection in ESAR's sense is about what is not there; a
   coverage threshold over what is there is a different operation that can look
   the same from outside.
3. `Retrieval planning = no` is the entry that carries the entire boundary. It
   is also the entry with the weakest support — the abstract implies it, but a
   two-stage design could still issue one re-retrieval. This is flagged in
   `notes/tacer.md` §7 as the most load-bearing unverified claim in the
   literature set.

**SC-RAG** is `unknown` across the row by decision, not by omission. See
DECISIONS D-001. Filling any cell would require inference from a title, which
the project has ruled out.

## What would make this matrix uncomfortable

Recorded in advance, so that the answer is not negotiated later:

- **If any readable method has `yes` on Gap detection and `yes` on Retrieval
  planning**, the contribution narrows to "the combination, plus budget-aware
  stopping", which is a much weaker claim than the current framing and would
  require the contribution statement to be rewritten.
- **If any readable method has `yes` on adaptive stopping with a budget signal**,
  H3′ loses its distinctiveness and the budget-aware stopping policy becomes an
  engineering refinement rather than a contribution.
- **If TACER turns out to issue new queries**, the timing axis in the boundary
  collapses and the only remaining difference is the action space.

None of these outcomes invalidates the experiment — the experiment tests
whether structure helps against B9 regardless — but each changes what the paper
can claim, and the claim is the thing that has to be written last.

## Reading order

TACER first (highest priority per SPEC §6.1), then IRCoT and Self-RAG (the two
closest baselines), then GraphRAG (the "structured representation" ambiguity),
then RAPTOR and AgenticRAGTracer. SC-RAG never.

## Effect on this project

Each `partial` or `yes` discovered in a readable paper is a candidate boundary
revision, and `publication/contribution_boundary.md` must be updated in the
same pass rather than afterwards.
