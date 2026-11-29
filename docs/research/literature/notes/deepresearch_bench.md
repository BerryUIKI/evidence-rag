# deepresearch_bench — "DeepResearch Bench"

**Registry entry:** docs/research/literature/paper_registry.yaml (`id: deepresearch_bench`)
**Access:** open (project page and paper PDF)
**Read:** project page, 2026-11-30 — `review_status: unread` for the paper itself
**Reviewer confidence:** medium on the evaluation frameworks, none on the benchmark construction

> **Partial note.** The two frameworks are verified from the project page. The
> rest is a skeleton.

## What it is `[project page]`

100 PhD-level research tasks, 50 Chinese and 50 English, across 22 domains.
Evaluates complete research reports rather than isolated QA answers. Two
frameworks:

- **RACE** — Reference-based Adaptive Criteria-driven Evaluation with Dynamic
  Weighting. Four dimensions: **Comprehensiveness, Depth, Instruction-Following,
  Readability**. Uses comparison against high-quality references with adaptive,
  dynamically weighted criteria.
- **FACT** — Framework for Factual Abundance and Citation Trustworthiness.
  Reports **Citation Accuracy** and **Effective Citations**, plus an overall
  FACT score. The page does not give the aggregation formula.

## Role in this project, as fixed by SPEC

| Where | What SPEC says |
|---|---|
| §5.5 | "End-to-end evaluation: evaluate complete research reports rather than isolated QA answers" |
| §5.7 | Priority **6 of 6** — last |

Priority 6 of 6, and there is no baseline that uses it. That is a real signal
about scope: DeepResearch Bench evaluates a *product-shaped* output (a
long-form report), while Phase 1 evaluates a *research-shaped* question (does
structured state improve retrieval decisions). SPEC §14.2 separates the product
and research tracks and states that product feature completion is not evidence
of academic contribution. This benchmark sits on the product side of that line.

## What to establish when reading

- Whether RACE and FACT can be applied to short-form answers at all, or require
  a full report. This decides whether the benchmark is usable in Phase 1 or is
  deferred to Phase 2.
- Whether FACT's Citation Accuracy is computable from a per-query record like
  `schemas/per_query_result.json`, which stores `answer.citations`.
- Whether the Chinese/English split is balanced enough for a per-language
  report, given SPEC §4.3's prohibition on aggregating across conditions that
  could hide differences.

## Intersection with ESAR — to be written after reading

Shallow, and mostly on the synthesis component (§3.1.F). ESAR's requirements
there — claims traceable to sources, conflicting evidence not silently
discarded, remaining uncertainty reported — are close to what FACT measures.
If FACT can be applied per query rather than per report, it is the most
promising candidate metric for evaluating §3.1.F.

## What is not answered

- The FACT aggregation formula.
- Whether the reference reports used by RACE are public, which determines
  whether the evaluation is reproducible by this project.
- Cost: 100 long-form tasks with LLM judges is expensive relative to the
  information it adds in Phase 1.

## Effect on this project

- `docs/research/specification/evaluation_protocol.md` — only if FACT proves
  applicable per query. Otherwise the protocol records why the benchmark is
  deferred, which is more useful than silently omitting it.
