# Literature review

**Version 2 — 2026-11-30.** Rewritten after reading TACER, IRCoT, Self-RAG and
GraphRAG in full. Version 1 was written when the gap matrix was almost entirely
`unread`; its arguments were about what *would* change if the papers said certain
things. This version states what they say.

**Input:** `research_gap_matrix.md` (4 of 6 neighbour rows filled from full text),
the four notes, and `gate1_evidence.md`.

**Rule carried from SPEC §6.1 and Gate 1:** no comparative statement about SC-RAG
appears anywhere in this document beyond noting it exists and that its mechanism
is unknown. Its row in the matrix is `unknown` by decision (D-001). There is a
mechanical check for this at the bottom.

---

## 1. Why the problem is worth studying

Three independent sources now say the same thing, and they say it from different
directions.

**From the benchmark side.** AgenticRAGTracer reports that the strongest model
reaches 22.6% exact match on its hardest subset, with failures concentrated in
chains that **stop too early or extend too far** (`notes/agenticragtracer.md` §1).
Step allocation is a measurable, dominant failure mode — not a hypothetical one.

**From the iterative-baseline side.** IRCoT's own Limitations section names it as
open work: "Future work can focus on, for instance, **dynamically deciding when to
retrieve more information and when to perform additional reasoning with the current
information**." (`notes/ircot.md` §3)

**From the context-control side.** TACER's central finding is that "retrieval-score
concentration is not a reliable proxy for answer-level evidence sufficiency" and
that adapting *k* alone "can under-select evidence, especially for distributed and
multi-hop tasks" (`notes/tacer.md` §3).

Three groups, three instruments, one conclusion: **the decision of when and what to
retrieve is not solved by the mechanisms the literature currently ships.**

That is the motivation, and it is now supported by evidence rather than by the
spec's own assertion. What it still does not establish is that **ESAR's** answer
works — that is Gate 5's question, and it belongs to B9 and B10.

## 2. What the four nearest neighbours actually do

The matrix's six columns compress four systems into a table. What the table loses
is *why* each cell has the value it does, and that is where the boundary lives.

### TACER — post-retrieval context control

One retrieval per query. "All methods in a retrieval condition share the same
candidate list; only the context policy changes" (§3.1). It decides how much of
that list enters the prompt, in what form, and whether to run a second generation
pass over a wider slice (`notes/tacer.md` §2).

It has an evidence-coverage signal — a lexical query-coverage score over the
candidates — and it expands on weak-answer signals. So it overlaps ESAR on *the
presence of a coverage signal*, and the overlap must be conceded rather than
argued around.

**It cannot introduce evidence that retrieval did not return.** That is its own
limitations section, not an inference (`notes/tacer.md` §2.1).

### IRCoT — interleaved reasoning and retrieval

Up to 8 rounds. The next query **is the last chain-of-thought sentence** (§3.1). A
CoT text chain and a bag of at most 15 paragraphs accumulate; nothing structured
does.

Two things about its stopping are worth more than the rest of its description:

- It terminates when the generated CoT contains the string `"answer is"`. That is a
  **fluency** signal. A model that hallucinates an early answer stops early; a
  model that hedges runs to the cap.
- The mapping from state to action is fixed. The content varies; the rule does not,
  because there is one action.

IRCoT proved that interleaving works — up to 21 retrieval points and 15 QA points
over one-step retrieval. It did not ask whether the decision rule matters, and its
authors say so (`notes/ircot.md` §3).

### Self-RAG — a learned retrieval trigger inside generation

Not an iterative-retrieval method. At each segment it decides **whether** to
retrieve, via a reflection token whose probability is thresholded; when it does, K
passages are processed in parallel and a beam search picks the continuation
(`notes/self_rag.md` §2).

It has no state that accumulates. The reflection tokens are per-segment,
per-passage judgements — `IsSup` scores the current segment against the current
passage, and knows nothing about what earlier segments established.

It is the closest thing in the literature to ESAR's premise that the retrieval
decision belongs inside generation rather than in a fixed pipeline. It answers a
different question: **whether**, not **what**.

### GraphRAG — a corpus graph, not a search state

Builds an entity/relation/claim graph over the corpus **offline**, partitions it
with hierarchical Leiden community detection, pre-generates a community summary for
each partition, and at query time map-reduces those summaries (`notes/graphrag.md`
§2).

Nothing is conditioned on the query until the final map-reduce; nothing accumulates
during a task. Its graph represents what the documents *contain*, not what the
search has *established*.

And it targets a different task by design: its question-generation algorithm
requires questions that "do not require retrieval of specific low-level facts"
(§3.2, Algorithm 1).

## 3. The boundary, stated against each

The four sections above were written to make the boundary checkable rather than
asserted. Each claim below cites the neighbour's own text.

**Against TACER — the ability to introduce evidence.** TACER cannot recover what
retrieval never found; ESAR can. Timing and action-space differences follow from
that, rather than being the primary statement. This ordering matters because a
reader can verify the first claim in one paragraph of TACER's limitations section,
where the timing claim needs §3.1.

**Against IRCoT — a state, not a chain; a policy, not a rule; evidence, not
fluency.** Three separate distinctions, and each maps to a different column of the
matrix. The stopping one is the sharpest: a string match is not an evidence
signal, and that is checkable from the method description.

**Against Self-RAG — "what", not "whether".** Not a weaker answer to the same
question; an answer to a different one. Treating them as competing methods would be
misleading, and the boundary document says so explicitly.

**Against GraphRAG — the corpus, not the search.** The overlap between the two
papers is lexical: both say "structured representation". The objects differ in
what they represent, when they are built, and whether they are conditioned on the
question.

**Against SC-RAG — nothing.** Its mechanism is unknown (D-001) and no priority
claim is made. Its unknown cells stay unknown.

## 4. The argument the matrix actually makes

No single contrast proves anything. Read together, the four completed rows do:

| Neighbour | Multi-round | Introduces evidence | Accumulates task state | Stops on an evidence signal |
|---|---|---|---|---|
| TACER | no (post-retrieval) | no | no | n/a |
| IRCoT | yes (≤8) | yes | chain only | no (fluency) |
| Self-RAG | n/a (single-pass) | yes, once | no | n/a |
| GraphRAG | n/a (offline index) | no | corpus graph, not task state | n/a |
| **ESAR** | **yes** | **yes** | **yes** | **yes** |

**No neighbour has both of the last two columns.**

This is a description of four published systems, checkable row by row. It is
deliberately not phrased as a novelty claim, because it is not one. The
contribution is whether the combination *helps*, and that is untested.

**One honest caveat about the table.** The last two columns are not independent of
the first. A system with no multi-round retrieval has no stopping question — which
is why three rows say `n/a` rather than `no`. The matrix's value is in the second
and third columns, where all four neighbours have real values and all four differ
from ESAR.

## 5. What the reading changed

Recorded because v1 made predictions, and a review that does not check its own
predictions is a review that does not learn.

| v1 predicted | What happened |
|---|---|
| "TACER issues new queries → the timing axis collapses" | **It does not.** One retrieval per query, confirmed in §3.1 and §7. The boundary got stronger, not weaker. |
| "Self-RAG's critique operates on task-level gaps → the Stopping Policy loses distinctiveness" | **It does not.** The critique is per-segment and per-passage. Self-RAG has no multi-round retrieval to stop. |
| "Any readable method shows gap detection plus retrieval planning → the contribution narrows to the combination" | **None does.** No neighbour has the combination. |
| "GraphRAG is corpus-level vs task-level — to be confirmed" | **Confirmed**, and more strongly than expected: GraphRAG explicitly excludes fact-retrieval questions. |

Three predictions of narrowing were wrong, and all three were wrong in the
project's favour. That is exactly the outcome that should make a reader suspicious,
so it is worth stating why the readings are trustworthy: each conclusion is quoted
from the paper's own method or limitations section, and each is recorded in a note
with the section number. A future reader can check any of them in minutes.

## 6. Two findings that changed the plan rather than the boundary

**B6 (Self-RAG) is dropped.** It cannot be run fairly here: it needs 4×A100
fine-tuning and reflection-token probabilities a black-box API does not expose, and
its released checkpoints are a different base model from every other condition.
Using them would compare models, which §7.1 forbids; approximating it with prompts
would not be Self-RAG. D-014.

**The primary endpoint has a precedent.** IRCoT rejected Recall@k and
Precision@k because retrieved-set size varies across conditions, and substituted
budget-normalized gold recall — which is `gold_relative_coverage`. It was proposed
here as a design choice; it is not one. `evaluation_protocol.md` §2.1 now cites it.
D-013.

## 7. What is still open

**RAPTOR** is the only unread neighbour. SPEC files it as "hierarchical document
retrieval" and includes it as a local retrieval comparison, not a near neighbour,
and it has no Phase 1 consumer. It cannot change the boundary.

**The literature review cannot tell you whether ESAR works.** Nothing in this
document bears on that. The four rows establish that the space ESAR targets is not
occupied; they say nothing about whether ESAR occupies it well.

## 8. What would still force a rewrite

Carried forward, with the resolved items struck:

- ~~TACER issues new queries.~~ **Resolved: it does not.**
- ~~Self-RAG's critique operates on task-level gaps.~~ **Resolved: it does not.**
- ~~Any readable method shows gap detection plus retrieval planning.~~ **None
  does.**
- **SC-RAG's full text becomes available and shows a structured evidence state
  with gap-driven retrieval.** This remains live. If it happens, the novelty
  framing is rewritten; the cost is an introduction edit, not a redesign (D-001).
- **The pilot shows B10 captures most of B11's gain.** Not a boundary problem — a
  result. It would make the paper a negative result about state complexity, which
  `contribution_boundary.md` §3 already anticipates.

## Gate 1 self-check

| Requirement (SPEC §12) | Evidence |
|---|---|
| TACER distinction stated as timing and action space | §3 above; stronger form in `contribution_boundary.md` §2.1 |
| Contribution statement names which item is a finding | `contribution_boundary.md` §1 and §3 |
| SC-RAG cited at title level, unknowns marked, no priority claim | §3 above; `notes/sc_rag.md`; matrix row `unknown` |
| No claim of being first, or novel relative to SC-RAG | mechanical check below |

The mechanical check:

```
grep -rniE 'the first to (propose|introduce|study)|novel relative to sc-rag' docs/
```

Hits are permitted only inside prohibition lists — the tables that state what must
not be written, and SPEC §12's own text stating the rule. Re-run on every
documentation change.

Full Gate 1 evidence: `gate1_evidence.md`.
