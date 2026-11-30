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
| `n/a` | The method's architecture makes the question inapplicable, rather than answered negatively |
| `unread` | Not established. Neither yes nor no |
| `unknown` | Not establishable from available material |

The distinction between `unread` and `unknown` matters: `unread` is a task,
`unknown` is a closed door. **`n/a` is different again** — it records that the
column's question does not apply to that method, which is not the same as failing
it. Self-RAG is the first row to need the value.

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
| **Self-RAG** | `no` — reflection tokens are per-segment, per-passage judgements; nothing accumulates across steps | `partial` — `IsSup` judges whether the current segment is supported by the current passage; **local, not task-global** | `no` — decides **whether** to retrieve, not **what** to retrieve | `n/a` — no multi-round retrieval, so there is no stopping question to answer | **post-retrieval** (inside generation) | `no` — a decoding threshold and critique weights, not a call or token cap |
| **GraphRAG** | `partial` — a corpus-level entity/relation/claim graph built offline; **not about the search** | `n/a` — no notion of what an investigation lacks; the graph is corpus content, not task state | `n/a` — no retrieval loop at query time; map-reduce over pre-computed community summaries | `n/a` | **n/a** — no per-query retrieval decision exists | `no` |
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

### Self-RAG — read in full (2026-11-30)

Details in `notes/self_rag.md`. Three entries need explanation.

**Evidence tracking: `no`, and this is surprising.** Self-RAG generates reflection
tokens per segment and per passage, but nothing accumulates across steps. At each
retrieval trigger the generator processes K passages in parallel and a beam search
picks the best continuation (§3.3). There is no record of what has been retrieved
and no representation of what the task has established.

**Retrieval planning: `no`, and precisely so.** Self-RAG answers **whether** to
retrieve. It does not answer **what** to retrieve given what is already known —
there is no multi-round retrieval at all.

**Adaptive stopping: `n/a`, not `no`.** The column's question does not arise,
because there are no retrieval rounds to terminate. Recording this as `no` would
imply Self-RAG tried and failed at something it never attempted. This is the first
row to need the `n/a` value, which is why the legend gained one.

**Why the row still matters:** Self-RAG is the closest thing in the literature to
"the retrieval decision lives inside generation rather than in a pipeline" — which
is ESAR's premise too. It is a different answer to the same question, and the
contrast is useful in related work even though the comparison as a baseline is not
fair.

### GraphRAG — read in full (2026-11-30)

Details in `notes/graphrag.md`. **This row is mostly `n/a`, and that is the finding.**

GraphRAG builds a corpus-level entity/relationship/claim graph offline, partitions
it with hierarchical Leiden community detection, pre-generates a summary per
community, and answers a query by map-reducing those summaries (§3.1). Nothing is
conditioned on the query until the map-reduce step, and nothing accumulates during
a task.

It scores `n/a` on most columns because **it does not make per-query retrieval
decisions at all** — the columns ask questions about a search process that
GraphRAG does not have. Recording `no` would imply it tried and failed; `n/a` is
the accurate value.

**The decisive text is GraphRAG's own task definition.** Its question-generation
algorithm requires questions that "require understanding of the entire corpus" and
that "**do not require retrieval of specific low-level facts**" (§3.2, Algorithm
1). GraphRAG is built for global sensemaking and explicitly not for fact-seeking
questions — which is what BrowseComp-Plus and MuSiQue contain and what every
condition in this project is asked to answer.

So the two systems are not competing for the same task, and the §6 table's phrase
"structured evidence representation" is a **false overlap**: GraphRAG's structure
represents the corpus, ESAR's represents the search.

### The one baseline that cannot be run

Reading Self-RAG in full settles a question SPEC §7 had only flagged. B6 requires
(a) fine-tuning a 7B model on 4×A100 and (b) access to reflection-token
probabilities, which the paper states are unavailable from black-box APIs
(Appendix A.2). Neither is available here.

`notes/self_rag.md` §5 sets out the four options and recommends dropping B6 from
Phase 1 with the reason recorded, rather than substituting a prompted approximation
under the same ID. A mislabelled baseline invites exactly the attribution error
SPEC §14.4 forbids.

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

**4 of the 6 neighbour rows are filled in full** — TACER, IRCoT, Self-RAG,
GraphRAG, all read end to end on 2026-11-30. RAPTOR remains `unread`; SC-RAG is
`unknown` by decision.

*(The matrix has 7 rows: 6 neighbours plus the ESAR target. Earlier status lines in
this file said "of 8", which was a miscount — AgenticRAGTracer and BrowseComp-Plus
are benchmarks, not methods, and do not belong in a method matrix.)*

**Every work SPEC §6.1 names as decisive for the contribution boundary has now
been read.** The four completed rows:

| Neighbour | Retrieval rounds | Introduces evidence | Accumulates state | Stops on a signal |
|---|---|---|---|---|
| TACER | 0 (post-retrieval) | no | no | n/a |
| IRCoT | up to 8 | yes | text chain only | no (fluency) |
| Self-RAG | n/a (conditional, single-pass) | yes, once | no | n/a |
| GraphRAG | n/a (offline index) | no | no (corpus graph, not task state) | n/a |
| **ESAR** | multi | yes | **yes** | **yes** |

No neighbour has both of the last two. That is the shape of the contribution,
stated in the terms the matrix columns already use.

Remaining: **RAPTOR** — lowest priority, a local retrieval comparison with no
Phase 1 consumer. It cannot change the boundary.

## Reading order

TACER first (highest priority per SPEC §6.1), then IRCoT and Self-RAG (the two
closest baselines), then GraphRAG (the "structured representation" ambiguity),
then RAPTOR and AgenticRAGTracer. SC-RAG never.

## Effect on this project

Each `partial` or `yes` discovered in a readable paper is a candidate boundary
revision, and `publication/contribution_boundary.md` must be updated in the
same pass rather than afterwards.
