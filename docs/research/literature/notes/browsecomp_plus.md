# browsecomp_plus — "BrowseComp-Plus: A More Fair and Transparent Evaluation Benchmark of Deep-Research Agent"

**Registry entry:** docs/research/literature/paper_registry.yaml (`id: browsecomp_plus`)
**Access:** open (arXiv 2508.06600; dataset on Hugging Face; code on GitHub)
**Read:** abstract, project page, and the Hugging Face dataset card, 2026-11-30
**Reviewer confidence:** high on dataset shape, low on the paper's own analysis

## 1. What it does `[abstract + dataset card]`

Derived from BrowseComp. Uses a **fixed, curated document collection** so that
deep-research evaluation is reproducible and controlled. Each query has
human-verified supporting documents and mined challenging negatives. The stated
purpose is to separate retrieval quality from LLM capability and to support
analysis of retrieval effectiveness, citations and context engineering.

**Reported baselines** `[project page]`: Search-R1 with BM25 3.86%; GPT-5
55.9%; GPT-5 with Qwen3-Embedding-8B 70.1%; GPT-5 with Google Search API 59.9%.
Best retriever-only result 20.3 nDCG@10.

## 2. Mechanism

As a benchmark:

- **Evidence representation** `[dataset card]`: per-query `gold_docs` and
  `evidence_docs`, plus `negative_docs`.
- **Retrieval decisions** `[project page]`: not prescribed. Agents choose freely
  or use a fixed retriever, and search-call counts are recorded rather than
  capped.
- **Stopping** `[project page]`: not prescribed. GPT-5 and o3 average more than
  20 search calls per query; Qwen3-32B and SearchR1-32B fewer than 2.
- **Budget** `[project page]`: measured, not bounded. There is no fixed
  retrieval cap in the official protocol.

## 3. Intersection with ESAR

Two intersections, and one of them is a risk rather than an affinity.

**The affinity:** the benchmark's design goal — separating retrieval quality
from downstream reasoning quality — is the same separation SPEC §9.5 and §9.6
require. The 2×2 table and the gold-evidence endpoint are aligned with what the
benchmark was built to support.

**The risk:** the official protocol places **no retrieval budget cap**. Agents
are scored on accuracy and search calls are reported alongside. SPEC §7.1
requires budgets to be *equivalent across conditions*, which is a stricter
constraint than the benchmark imposes. This project's budget-equated protocol
is therefore **not directly comparable** to the published leaderboard numbers,
and the report must say so rather than inviting the comparison.

## 4. Difference from ESAR

Not a method comparison. The relevant difference is in how the benchmark is
used:

| | BrowseComp-Plus official protocol | This project |
|---|---|---|
| Retrieval budget | Unbounded, search calls reported | Capped and equated across conditions |
| Primary score | Accuracy, judged by GPT-4.1 | Endpoint selected by Week 2 calibration (§9.5) |
| Retrieval metrics | Recall@5/@100/@1000, nDCG@10 | Same names, per §9.1 |
| Reporting unit | Aggregate leaderboard | Per-query records, paired analysis (§10) |

## 5. What is reusable

- **Metric vocabulary**, per SPEC §9.1: retriever-level Recall@5 / @100 / @1000
  and nDCG@10; agent-level Accuracy, Recall, Search Calls, Calibration Error.
  Using the benchmark's own names makes cross-paper comparison possible.
- **The official evaluation harness** (`github.com/texttron/BrowseComp-Plus`)
  rather than a bespoke one.
- **Field structure**: `query_id`, `query`, `answer`, `evidence_docs`,
  `gold_docs`, `negative_docs`; document objects carry `docid`, `text`, `url`.

## 6. What is not answered

- **All fields except `query_id` are obfuscated.** The decoding scheme must be
  established before any corpus work; this is Week 2's first task and Gate 2a's
  first check.
- Whether `gold_docs` (≈2.9/query) and `evidence_docs` (≈6.1/query) are
  annotated on the same basis, which determines what "complete coverage" means.
- How `negative_docs` were mined, since that shapes the difficulty of the
  retrieval task and therefore the headroom measured in Week 2.

## 7. Unverified

- The exact relationship between this benchmark's query set and BrowseComp's.
  The paper describes derivation; the overlap has not been checked here.
- Whether the 2.9 `gold_docs` and 6.1 `evidence_docs` figures are stable across
  the full 830-query set or are headline averages over a subset.

## 8. Effect on this project

- `docs/research/datasets/audit_plan.md` — the obfuscation check is Gate 2a's
  first requirement.
- `docs/research/specification/evaluation_protocol.md` — metric names come from
  here; the budget-equivalence caveat in §3 above belongs in the protocol's
  comparability section.
- `docs/architecture/decision_register.md` A-03 (index and corpus storage) —
  the 100,195-document, 2.78 GB figure is the load to plan for.
