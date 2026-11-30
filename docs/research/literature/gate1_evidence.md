# Gate 1 evidence — literature

**Gate 1** (SPEC §12): the team can clearly explain how ESAR differs from IRCoT,
Self-RAG, TACER and other relevant approaches, and has stated what it can and
cannot say about SC-RAG.

This file is the evidence. Each criterion below is checkable against a specific
paragraph of a specific document.

**Status:** the literature half of Gate 1 is **ready for review**. It is not
declared passed here — that is a decision for the review, recorded in
`Dataset_Audit_v1.md`'s sibling, `Phase_1_Research_Gate_Report.md`.

---

## Criterion 1 — the TACER distinction is stated as timing and action space

**Required by:** SPEC §12 Gate 1, item 1.

| Where | What |
|---|---|
| `notes/tacer.md` §4 | The comparison table and the load-bearing statement |
| `contribution_boundary.md` §2.1 | The statement as it will appear in a draft |
| `research_gap_matrix.md` | TACER's row, filled from the full text |

**The statement, verbatim from the boundary document:**

> TACER cannot introduce evidence that retrieval did not return. ESAR can.

**Supported by TACER's own text**, not by inference:

- §3.1: "All methods in a retrieval condition share the same candidate list; only
  the context policy changes."
- §7: "TACER … cannot recover evidence that retrieval never found."

**Why this is stronger than SPEC §12's wording.** The spec asks for a distinction
in terms of timing and action space. The reading established a stronger one, and
the boundary document now leads with it while keeping timing and action space as
consequences. That is a strengthening, not a departure — Gate 1 asks that the
distinction be explicable, and this one is explicable *and* verifiable from a
single paragraph of the source.

---

## Criterion 2 — the contribution statement names which item is a finding

**Required by:** SPEC §12 Gate 1, item 2; SPEC §6.1.

| Where | What |
|---|---|
| `contribution_boundary.md` §1 | The five candidates sorted into four design choices and one finding |
| `contribution_boundary.md` §3 | The statement itself, with `[RESULT]` unfilled |
| `contribution_boundary.md` §3 | The five observations that would force each clause to be rewritten |

The finding is item 5: *experimentally demonstrated incremental value over strong
agentic baselines*. Items 1–4 are the method.

---

## Criterion 3 — SC-RAG is cited at title level, unknowns marked, no priority claim

**Required by:** SPEC §12 Gate 1, item 3; DECISIONS D-001.

| Where | What |
|---|---|
| `notes/sc_rag.md` | Title-level record; every mechanism question marked unknown |
| `research_gap_matrix.md` | Entire SC-RAG row is `unknown` |
| `contribution_boundary.md` §2.2 | The prohibited-phrasing table |
| `paper_registry.yaml` | `access_status: closed`, `review_status: title_only`, with the six verification routes that failed recorded |

**The one thing the title licenses** — that the named mechanism is self-corrective
chain-of-thought, a reasoning-trace rather than a state construct — is labelled as
inferred wherever it appears.

---

## Criterion 4 — no document claims ESAR is first, or novel relative to SC-RAG

**Required by:** SPEC §12 Gate 1, item 4.

Checked mechanically:

```
grep -rniE 'the first to (propose|introduce|study)|novel relative to sc-rag' docs/
```

The only hits are inside prohibition lists — the tables that state what must not
be written, and SPEC §12's own text stating the rule. No document asserts it.

**Re-run this check on every documentation change.** It is cheap and the failure
mode is a single sentence that would fail Gate 1.

---

## What was read, and how

| Work | Access | Read | Notes |
|---|---|---|---|
| **TACER** | ACL PDF | **full text** | `notes/tacer.md` |
| **IRCoT** | ACL PDF | **full text** | `notes/ircot.md` |
| **Self-RAG** | ICLR PDF | **full text** | `notes/self_rag.md` |
| **GraphRAG** | arXiv 2404.16130v2 | **full text** | `notes/graphrag.md` |
| **AgenticRAGTracer** | ACL abstract + project | abstract | `notes/agenticragtracer.md` |
| **BrowseComp-Plus** | arXiv abstract, project page, dataset card | abstract + metadata | `notes/browsecomp_plus.md` |
| **DeepResearch Bench** | project page | project page | `notes/deepresearch_bench.md` |
| **SC-RAG** | closed | nothing | `notes/sc_rag.md` |
| **RAPTOR** | ICLR proceedings | nothing | skeleton; no Phase 1 consumer |

**All four works SPEC §6.1 identifies as decisive for the boundary have been read
in full.** That is the substantive requirement; the two remaining unread items
cannot change the boundary:

- **RAPTOR** is a local retrieval comparison with no Phase 1 consumer, and the
  spec files it as "hierarchical document retrieval", not as a near neighbour.
- **AgenticRAGTracer** and **BrowseComp-Plus** are a benchmark and a dataset. Their
  abstracts suffice for their roles.

---

## What Gate 1 can and cannot certify

**Can certify:** that ESAR is distinguishable from the four nearest neighbours on
axes that each neighbour's own text supports, and that the contribution statement
does not overreach.

**Cannot certify:** that the distinction is *worth anything*. Gate 1 is about
whether the boundary can be stated clearly, not about whether crossing it produces
a better system. That is Gate 5's question, and it is answered by B9 and B10.

**Cannot certify:** anything about SC-RAG beyond its title. D-001 records the
accepted risk — if SC-RAG already implements a structured state with gap-driven
retrieval, the novelty framing must be rewritten. That risk is bounded to an
introduction edit, and it is named rather than hidden.

---

## The matrix as a whole, which is the real argument

No single row proves the contribution. The matrix does, by elimination:

| Neighbour | Multi-round | Introduces evidence | Accumulates task state | Stops on an evidence signal |
|---|---|---|---|---|
| TACER | no (post-retrieval) | no | no | n/a |
| IRCoT | yes (≤8) | yes | text chain only | no (fluency string) |
| Self-RAG | n/a (single-pass) | yes, once | no | n/a |
| GraphRAG | n/a (offline) | no | corpus graph, not task state | n/a |
| **ESAR** | **yes** | **yes** | **yes** | **yes** |

**No neighbour has both of the last two columns.** That sentence is a description
of the matrix, checkable row by row. It is deliberately not phrased as a novelty
claim, because it is not one — it is an observation about four published systems,
and the contribution is whether the combination *helps*, which the experiment
answers.

---

## Two findings that change the plan rather than the boundary

Recorded here because they came out of Gate 1 work and affect other documents:

1. **B6 (Self-RAG) is dropped.** It cannot be run fairly on this machine — needs
   4×A100 fine-tuning and reflection-token probabilities a black-box API does not
   expose. DECISIONS D-014.

2. **The primary endpoint has a precedent.** IRCoT rejected Recall@k for exactly
   the reason this project faces and substituted budget-normalized gold recall.
   `evaluation_protocol.md` §2.1 now cites it. DECISIONS D-013.

Neither changes the boundary. Both change what the gate report should say.
