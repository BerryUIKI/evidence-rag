# graphrag — "From Local to Global: A Graph RAG Approach to Query-Focused Summarization"

**Registry entry:** docs/research/literature/paper_registry.yaml (`id: graphrag`)
**Access:** open (arXiv 2404.16130v2)
**Read:** full text, 2026-11-30 — §3 method, §3.2 task construction, §4 experiments
**Reviewer confidence:** high

---

## 1. What it does

Builds a **corpus-level graph index with an LLM at indexing time**, then answers
questions by map-reducing over pre-generated community summaries.

Pipeline:

1. Chunk source documents.
2. LLM-extract entities, relationships and claims from each chunk.
3. Aggregate duplicate instances into nodes and edges; edge weight = duplication count (§3.1.3).
4. Leiden community detection, hierarchically, down to leaf communities (§3.1.4).
5. Pre-generate a summary for every community (§3.1.5).
6. At query time: each community summary produces a partial answer, which is scored
   and map-reduced into the global answer.

Reported gain: better comprehensiveness and diversity than conventional RAG on
global sensemaking questions over corpora of roughly 1M tokens.

## 2. Mechanism — the question the brief asked

### 2.1 Is the structure corpus-level or task-level? **Corpus-level, and entirely offline.**

The graph is built **before any query exists**, from the corpus alone. §3.1.3
extracts entities and relations per chunk and aggregates duplicates across the
whole corpus. §3.1.4 partitions that corpus graph. §3.1.5 summarises all
communities.

Nothing in the pipeline is conditioned on a question. The index would be identical
for any query set over that corpus.

### 2.2 Does anything accumulate during a task? **No.**

At query time the system reads pre-computed summaries and map-reduces them. There
is no retrieval loop, no state that grows as the system works, no record of what
has been established and what has not.

### 2.3 Is the structure about evidence or about content? **About content.**

The graph represents **what the documents contain** — entities, their relations,
their claims — not **what the search has established**. There is no representation
of subquestions, gaps, contradictions, or coverage. A community summary describes
a topic; it does not describe the state of an investigation.

## 3. The decisive finding: GraphRAG targets a different task, by design

This is the sentence that settles the "structured representation" ambiguity, from
the question-generation algorithm (§3.2, Algorithm 1):

> "Generate M high-level questions that:
> - **Require understanding of the entire corpus.**
> - **Do not require retrieval of specific low-level facts.**"

And from the framing (§1):

> "[W]e propose an approach for **generating a set of questions [that] require
> global understanding** … rather than an explicit retrieval task." (para. 27)

GraphRAG is built for **global sensemaking**: "what are the main themes in this
corpus?" It is explicitly **not** built for questions whose answers depend on
retrieving specific facts — which is what BrowseComp-Plus and MuSiQue both
contain, and what every condition in this project is asked to do.

So the two systems are not competing for the same task. GraphRAG's structure is
the right answer to its question and the wrong instrument for this project's.

## 4. Intersection with ESAR

The intersection is **the word "structured"**, and the reading shows it is a false
overlap.

| | GraphRAG | ESAR |
|---|---|---|
| What the structure represents | Corpus content: entities, relations, claims | Search state: subquestions, gaps, contradictions, budget |
| When it is built | Offline, before any query | During the task, per query |
| Conditioned on the question | No | Yes, entirely |
| Changes during the task | No | Yes, every step |
| Used to decide | Which summaries to map-reduce | What to retrieve next |
| Task targeted | Global sensemaking | Fact-seeking multi-hop |

There is no shared mechanism. The overlap is lexical: both papers say "structured
representation", and §6's related-work table used exactly that phrase for
GraphRAG's relevance column.

## 5. Difference from ESAR

Not a difference of degree on a shared axis — a difference of what is being
represented. GraphRAG represents the **corpus**; ESAR represents the **search**.

The one thing worth noting as genuinely adjacent: GraphRAG's entity-relationship
and claim extraction produces a structure that *could* support a claim-level
evidence record. It does not use it that way — the extracted claims become
community summaries, not an evidence ledger — but the extraction step is closer to
ESAR's `supported_claims` than anything else in the matrix.

## 6. What this closes, and why it matters for Gate 1

The related-work table's GraphRAG entry said relevance: "structured evidence
representation". That phrase was the only one in the table that could plausibly
describe ESAR, which made GraphRAG the related-work entry most likely to be
mistaken for a prior version of the same idea.

**It is not.** The structure is corpus-level, offline, question-independent and
content-oriented; ESAR's is task-level, incremental, question-conditioned and
search-oriented. The distinction is clean and checkable from GraphRAG's own method
section.

This also **helps the contribution statement**: SPEC §6.1 permits "explicit
structured Evidence State" as a design choice but forbids claiming it as a
contribution, and GraphRAG was the concrete reason why "we use a structure" is not
a novelty claim. That reason now has a citation and a precise form.

## 7. What is not answered

- How GraphRAG performs on fact-seeking QA. The paper does not evaluate on that
  task, because it was not built for it. A future comparison would be
  uninformative — it would measure task mismatch.
- The indexing cost. Entity extraction over a corpus is LLM calls proportional to
  the number of chunks, which is a real cost the paper reports but does not
  foreground.

## 8. Unverified

Nothing load-bearing. Read from the text.

The paper's LLM-judged evaluation uses its own criteria (comprehensiveness,
empowerment, diversity, directness), which have not been independently validated
here — but no claim in this note depends on those numbers.

## 9. Effect on this project

**`contribution_boundary.md` §2.5** — rewritten from "structured representation is
not the contribution" (an assertion) to a precise statement of why the two
structures are different objects, with a citation.

**`research_gap_matrix.md`** — GraphRAG's row can be filled. Its column values are
interesting because several are `n/a` rather than `no`: GraphRAG does not make
retrieval decisions, so there is nothing for a "retrieval planning" column to score.

**Gate 1** — with this, all four works that §6.1 names as decisive for the
boundary have been read (TACER, IRCoT, Self-RAG, GraphRAG) plus AgenticRAGTracer
and BrowseComp-Plus. See `docs/research/literature/gate1_evidence.md`.
