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
| **IRCoT** | `partial` — a CoT text chain plus an unordered bag of ≤15 paragraphs; nothing structured, nothing queryable | `no` — no notion of what is missing, only of what has been said | `partial` — the next query is **the last CoT sentence**, a fixed mapping from content to action with no selection among actions | `no` — stops on the string `"answer is"` or at 8 steps; neither signal concerns evidence | **pre-retrieval**, but content-driven rather than policy-driven | `partial` — fixed caps (K per step, 8 steps, 15 paragraphs) for every query; nothing adaptive |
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

### IRCoT — read in full (2026-11-30)

Details in `notes/ircot.md`. Three entries carry weight:

**Gap detection: `no`.** IRCoT has no notion of what is missing. It has a bag of
paragraphs and a growing chain of sentences. Nothing represents "the second hop
cannot be resolved because the first hop's entity was never found."

**Retrieval planning: `partial`, and the qualifier is the whole point.** IRCoT's
next query *is* the last CoT sentence. The content varies with the reasoning, but
the **mapping from state to action is fixed**. There is one action and no choice
among actions. ESAR's claim is about the mapping, and IRCoT has no mapping to
compare against — which is why B5 is a mid-tier control, not the decisive one.

**Adaptive stopping: `no`, and this is the sharpest entry in the matrix.** IRCoT
terminates when the generated CoT contains the string `"answer is"`, or at 8
steps. The first is a **fluency signal**: the model stops because it wrote the
phrase, not because the evidence supports a conclusion. The second is a hard cap.
Neither concerns evidence. A hallucinating model stops early; a hedging one runs
to the cap.

**The authors call for exactly what ESAR proposes.** From their Limitations:

> "Future work can focus on, for instance, **dynamically deciding when to retrieve
> more information and when to perform additional reasoning with the current
> information**."

That is the closest baseline's own authors naming dynamic retrieval decision-making
as open work. It is the strongest citation available that the problem is
recognised as unsolved — and it says nothing about whether ESAR solves it.

### An independent corroboration worth recording

TACER's authors and IRCoT's authors point at the same gap from opposite ends.
IRCoT: the decision of *when to retrieve more* is open. TACER: retrieval-score
concentration is not a reliable proxy for evidence sufficiency, so *how much
context* must be decided separately.

Two independent acknowledgements strengthen §2.2's motivation. They do not
strengthen any claim about ESAR, and the review must keep that distinction.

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

**2 of 8 rows filled in full** — TACER and IRCoT, both read end to end on
2026-11-30. 5 are `unread`; 1 (SC-RAG) is `unknown` by decision.

The two completed rows already do useful work: they show the two axes of the
boundary separately. TACER is post-retrieval and cannot introduce evidence;
IRCoT is pre-retrieval and can, but has a fixed action rule and a fluency-based
stop. ESAR's claim needs both halves, and neither neighbour covers both.

Next: **Self-RAG** (the remaining closest baseline, and the one whose model
requirements make it a non-equivalent comparison), then **GraphRAG** (settles the
"structured representation" ambiguity). RAPTOR stays lowest — no Phase 1 consumer.

## Reading order

TACER first (highest priority per SPEC §6.1), then IRCoT and Self-RAG (the two
closest baselines), then GraphRAG (the "structured representation" ambiguity),
then RAPTOR and AgenticRAGTracer. SC-RAG never.

## Effect on this project

Each `partial` or `yes` discovered in a readable paper is a candidate boundary
revision, and `publication/contribution_boundary.md` must be updated in the
same pass rather than afterwards.
