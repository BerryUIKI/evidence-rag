# Research questions

**Status:** derived from SPEC §2.1 and §2.3. No original framing here — this
file exists so that the RQs, the hypotheses and the evaluation protocol all use
the same words.

## Primary question

> How can a RAG system dynamically plan and refine retrieval actions based on the
> evidence already acquired and the information gaps that remain unresolved, in
> order to improve multi-document reasoning under a constrained retrieval budget?

Source: SPEC §2.1, verbatim.

## What would count as an answer

The question has three load-bearing clauses, and each is a separate sub-question
with its own test. A result that answers one does not answer the others, and
collapsing them is the most likely way for this project to produce an
uninterpretable finding.

| Sub-question | Corresponds to | Answered when |
|---|---|---|
| **RQ1.** Does maintaining an explicit, machine-readable state improve retrieval decisions, relative to an agent holding the same information as unstructured text? | H1′ | A measured difference against B9, under an equated budget, exceeding the pre-registered MDE |
| **RQ2.** Does selecting actions from unresolved gaps outperform selecting them from a general sense of insufficiency? | H2′ | A measured difference against B10, and no loss against B9 |
| **RQ3.** Under an equal budget, does this improve evidence coverage *and* answer quality — and are those two effects distinguishable? | H3′ | Both measured, and cross-tabulated per query in the 2×2 of SPEC §9.6 |

## What would not count as an answer

Recorded because each of these is individually plausible and all of them are
uninformative:

- **Beating B7.** Fixed-round retrieval is deliberately weak. A win establishes
  that adaptivity beats rigidity — something already known. SPEC §7.
- **Beating B5.** IRCoT carries a reasoning chain, not a queryable state.
  Beating it is evidence about structure, but it is confounded by the state
  representation, and B9 exists to remove that confound.
- **A gain that disappears when the budget is equated.** SPEC §7.1, §14.4.
- **More coverage with flat answer quality, or vice versa.** That is one of the
  two failure signatures SPEC §9.6 defines, not a positive result.
- **A null result with no MDE.** SPEC Gate 5 item 5: a null that cannot be
  distinguished from an underpowered design answers nothing.

## Scope boundaries

**In scope, Phase 1:**

- Fixed-corpus retrieval over two public benchmarks (BrowseComp-Plus, MuSiQue).
- Single-turn research questions with an answer.
- Retrieval-budget-constrained conditions compared under equated budgets.

**Out of scope, Phase 1:**

- Open-web search (SPEC §4.2: deferred).
- The local-knowledge-base environment of SPEC §4.1 — no Phase 1 benchmark
  requires it, and `docs/architecture/decision_register.md` A-09 asks whether it
  should exist at all in this phase.
- Long-form report generation (DeepResearch Bench, priority 6 of 6).
- Multi-turn interaction.
- Any product-facing behaviour. SPEC §14.2: product feature completion is not
  evidence of academic contribution.

## Relationship to H4

H4 (cross-environment generalization) is a long-term objective and is **not**
tested in Phase 1 — see `hypotheses.md`. No sub-question above maps to it, and
no Phase 1 result may be reported as evidence for it.
