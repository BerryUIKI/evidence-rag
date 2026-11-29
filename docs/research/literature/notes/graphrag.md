# graphrag — "From Local to Global: A Graph RAG Approach to Query-Focused Summarization"

**Registry entry:** docs/research/literature/paper_registry.yaml (`id: graphrag`)
**Access:** open (Microsoft Research publication page)
**Read:** not yet — `review_status: unread`
**Reviewer confidence:** none. Nothing below is from the paper.

> **This note is a skeleton.** It contains no mechanism claims. Fill it from
> the text before citing it.

## Role in this project, as fixed by SPEC

| Where | What SPEC says |
|---|---|
| §6 table | "Entity and relationship graph retrieval" — relevance: "Structured evidence representation" |

GraphRAG is listed as related work, **not** as a baseline. There is no B-number
for it. That is a deliberate absence: §6 is the related-work table, §7 is the
baseline table, and only the latter carries IDs.

## Why it is in the near-neighbour list at all

Its relevance column says "structured evidence representation", which is the
one phrase in the §6 table that could describe ESAR. That makes this the
related-work entry most likely to be mistaken for a prior version of the same
idea, and the review should settle the question rather than leave it.

The distinction to test: GraphRAG builds a **graph over the corpus** —
entities, relationships, communities — and queries it. ESAR maintains a
**state over a task** — subquestions, gaps, contradictions, budget. One is a
representation of what the documents contain; the other is a representation of
what the *search* has and has not established.

If that distinction holds, the papers do not compete. It is plausible but
unverified.

## What to establish when reading

- **Evidence representation:** the unit of the graph — entities and relations,
  or claims and support?
- **When it is built:** offline over the corpus, or incrementally during a task?
  The second would narrow the distinction considerably.
- **Retrieval decisions:** how a query selects a subgraph, and whether the
  selection is iterative.
- **Stopping and budget:** whether either exists.

## Intersection with ESAR — to be written after reading

The word "structured" is doing the work in the §6 table and needs to be
disambiguated. If GraphRAG's structure is corpus-level and static, the
intersection is on *representation* in the abstract and not on *mechanism*.

## Effect on this project

- `contribution_boundary.md` — a paragraph establishing that "structured
  representation" is not by itself the contribution. SPEC §6.1 already forbids
  claiming structured representation as a contribution in the abstract; this
  paper is the concrete reason.
