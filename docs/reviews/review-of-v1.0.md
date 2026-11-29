# Review — Research RAG Project: Engineering Handoff & Phase 1 Execution Specification

**Document under review:** `writing-block.md`, v1.0, dated 2026-11-29
**Reviewer scope:** research design, contribution boundary, evaluation methodology, Phase 1 planning, repository structure
**Review date:** 2026-11-29
**Repository state at review:** `D:\dev\evidence-rag` — empty repository, `main` with zero commits. All content in this document is therefore design intent, not implemented artifact.

---

## 0. Summary Judgement

This is a **well-disciplined research handoff**, materially above the norm for a project of this scope. The document repeatedly refuses the traps that sink comparable projects: it forbids building the proposed method before baselines exist (§14.3), forbids attributing model-quality gains to the method (§14.4), forbids aggregating scores across retrieval environments (§4.3), and requires negative results to be preserved (§14.5). §12's closing paragraph — that a negative result does not invalidate the research, and the team should investigate whether retrieval quality is the actual bottleneck — is the correct scientific posture and should survive any revision.

It is **not yet a viable research design**, for four reasons:

1. **H2 as written is not falsifiable**, and the decisive baseline is missing from the baseline table.
2. **The candidate primary endpoint is uncalibrated** and may have no usable dynamic range on the primary benchmark.
3. **The near-neighbour positioning of TACER and SC-RAG undervalues the overlap**, so Gate 1 may be passed on an argument that will not survive review.
4. **The statistical plan omits minimum detectable effect (MDE) analysis**, which can render the whole experiment undesignable.

The single greatest risk is **not** that ESAR fails to work — the document has already prepared for that outcome. The risk is that **ESAR appears to work and the team cannot show that ESAR is what made it work**. Items (1) and (4) together produce exactly that outcome: a Phase 1 gate report full of "we see an improvement but cannot attribute it", which is the first question a reviewer will ask.

---

## 1. Factual verification of cited sources

Every quantitative claim in the document was checked against primary sources. Most are accurate; three require correction before the literature review begins.

### 1.1 BrowseComp-Plus — verified accurate

| Document claim | Verified |
|---|---|
| 100,195 documents | ✅ Matches the Hugging Face dataset card |
| 830 queries | ✅ Test split, 830 rows |
| ~6.1 evidence docs / query | ✅ |
| ~76.28 hard negatives / query | ✅ |
| ~2.9 gold docs / query | ✅ |
| Corpus download ~2.8 GB | ✅ 2.78 GB (`Tevatron/browsecomp-plus`); corpus also available separately |

**Omission worth recording:** all fields except `query_id` are **obfuscated**. This is not a blocker, but it forces a decoding step before any corpus inspection, chunking, or docid mapping can occur. The Phase 1 schedule does not budget for this, and §5.8's audit checklist does not include "verify that obfuscated fields decode correctly and that decoded docids map cleanly onto the corpus." Add both.

Also worth adopting: BrowseComp-Plus defines a specific metric vocabulary — agent-level **Accuracy, Recall, Search Calls, Calibration Error**; retriever-level **Recall@5 / @100 / @1000, nDCG@10** — and reports accuracy judged by GPT-4.1. Using the benchmark's own metric names and its official harness (github.com/texttron/BrowseComp-Plus) makes cross-paper comparison possible; inventing parallel metric names does not.

### 1.2 ClimbMix projection — **requires correction**

The document states:

> "only 57 of the original 830 queries passed strict validation when projected onto an independently constructed ClimbMix corpus" (§5.9)

This is **an outdated figure from v1 of the paper**. CMASS **v2** (revised 2026-10-26) retains **80** BrowseComp-Plus questions in the released suite (Table 2), with 11,450 BCP qrels. v1 had 57.

Second, the framing is off. The paper does not present itself as a study of "benchmark construction bias"; it presents a **projection and verification pipeline** onto a shared fixed corpus (ClimbMix, ~553M documents / ~400B tokens, assembled independently of the benchmark questions). Excluded questions fail for reasons including missing corpus evidence, unresolved alternative answers, conflicting evidence, and audit failure — and the pipeline explicitly allows controlled revision before exclusion.

**Recommended wording:** "BrowseComp-Plus evidence is tightly bound to its own curated corpus. CMASS v2, projecting BrowseComp-Plus onto an independently assembled ClimbMix corpus, retains only 80 of the 830 questions after grounding, answer-uniqueness, and completeness verification (v1 reported 57). Benchmark performance on the original corpus therefore should not be read as evidence of open-web generalization."

That sentence is defensible. The current one is not, and will be challenged in the first literature review meeting.

### 1.3 AgenticRAGTracer — verified, and under-exploited

1,305 samples confirmed; hop-aware, multi-domain; GPT-5 reaches only **22.6% exact match on the hardest subset**, with failure concentrated in chains that stop too early or extend too far relative to the task's logical structure.

The 22.6% figure is far more useful to the argument than the sample count. It is direct evidence that **premature termination and over-retrieval are measurable, dominant failure modes** — i.e. it is the empirical justification for ESAR's Gap Detector and Stopping Policy. It should appear in §2.2 (Research Motivation), not buried in a benchmark description in §5.4.

### 1.4 TACER — verified, but **mispositioned**

The document describes TACER as "adaptive context selection using retrieval-side and evidence-coverage signals, with an emphasis on token efficiency." Accurate, but the framing understates the overlap. TACER's actual mechanism: it uses **retrieval-side signals and evidence-coverage signals** to **route between compact evidence and broader context**, evaluated at 500 queries / 5 datasets / 2 generators, retaining 99.4% of Fixed Top-10 F1 at 60.4% token reduction (TACER) and 99.8% at 55.0% (Safe Adaptive Context).

So TACER's input includes evidence coverage, and its output is a decision about whether to expand. That occupies **the same functional position** as ESAR's Gap Detector (C) followed by Adaptive Retrieval Policy (D). The genuine distinction is narrower and must be stated precisely:

> **TACER is post-retrieval context control**: given an already-retrieved set, decide how much enters the prompt. One decision point, after retrieval, no further query issued.
> **ESAR is pre-retrieval action selection**: given the evidence state, decide what to retrieve next, over multiple rounds, with an action space that includes query rewriting, source diversification, and contradiction investigation.

That distinction is real, but it is a distinction of **timing and action space**, not of "using evidence coverage." Any Gate 1 argument built on the latter will be wrong.

### 1.5 SC-RAG — **unverifiable from the provided source**

`https://www.sciencedirect.com/science/article/pii/S0306457325003103` returns HTTP 403 to automated retrieval. The document's one-line characterisation ("investigates evidence-aware reasoning, self-correction, and inconsistencies between internal and external knowledge") is therefore **unverified second-hand description**.

*Post-review update (2026-11-30):* the bibliographic record was subsequently resolved through OpenAlex. The paper is **"Towards evidence-aware retrieval-augmented generation via self-corrective chain-of-thought"** (Li, Ke, Liu, Wang, Liu, He; *Information Processing & Management*, 2025; DOI `10.1016/j.ipm.2025.104369`). It is **closed access**, with no abstract in OpenAlex or Semantic Scholar and no open copy in either index. The 403 is therefore not a transient block: the full text is genuinely unavailable to this project. v1.1 handles this by containment (§6.1 of the handoff: no priority claim over SC-RAG, unknown cells marked unknown, Gate 1 decidable without it) rather than by requiring a reading that cannot happen.

This matters because §6.1 makes SC-RAG one of the two works that determine whether ESAR has a distinct contribution, and Gate 1 requires the team to "clearly explain how ESAR differs from ... SC-RAG." If SC-RAG already covers a substantial part of ESAR's Stopping Policy (E) and Synthesis (F) — which the description hints at — the contribution boundary must be redrawn.

**Original action proposed:** a human must read the SC-RAG paper in full during Week 1 and write the boundary from the source. No report may state a difference from SC-RAG until that happens.

**Action actually taken in v1.1:** containment. The reading cannot happen; the contribution was narrowed so that it does not depend on it. See `REVISION_PROPOSAL.md` item B2 for the reasoning and the accepted residual risk.

### 1.6 DeepResearch Bench — minor correction

§5.5 says "FACT evaluates retrieval and citation reliability." This is too loose. FACT ("Framework for Factual Abundance and Citation Trustworthiness") reports **Citation Accuracy** and **Effective Citations**, plus an overall FACT score. RACE scores reports on Comprehensiveness, Depth, Instruction-Following, and Readability. 100 PhD-level tasks, 50 Chinese / 50 English, 22 domains — as stated.

---

## 2. Research design — structural defects

### 2.1 [P0] H2 is not falsifiable, and the decisive baseline is missing

Gate 5 requires that pilots "provide a credible basis for testing whether the proposed method can improve performance or efficiency under equivalent budgets." H2 states that gap-driven action selection "can outperform fixed-round iterative retrieval."

Taken literally, H2 is close to tautologically true. B7 (Fixed Iterative Retrieval) is a deliberately weak control: it retrieves a fixed number of rounds regardless of whether evidence is sufficient. Any adaptive policy — including a badly implemented one — will beat it on coverage or efficiency, especially if budgets are not strictly equated. A hypothesis that cannot fail is not a research hypothesis.

The comparison that actually decides whether ESAR is a contribution is mentioned once in §7.1:

> "ESAR vs. a strong LLM-based retrieval agent using the same tools and the same retrieval budget."

This is correct, and it is the most important sentence in §7 — yet **it is assigned no baseline ID**. B0–B8 contains no such row. The one comparison that determines the paper's fate is a parenthesis.

**Two baselines must be added:**

- **B9 — Strong LLM Agent (same tools, same budget).** Same model, same retriever/reranker interface, same retrieval budget, same tool access, same source metadata. The only difference from ESAR is that its working memory is a natural-language scratchpad with **no structured Evidence State**. This is the only clean test of "does structuring the state help."
- **B10 — Trivial Dedup Agent.** B9 plus one rule: maintain a blacklist of already-seen docids and never re-retrieve them. Implementable in an afternoon.

**Why B10 is non-negotiable:** if B10 captures most of ESAR's gain, the contribution collapses to "deduplication" and the Evidence State mechanism is unjustified. This is testable in Week 5 at near-zero cost. Without it, six months of Phase 2 work can be invalidated by a single reviewer sentence.

**H2–H3 should be rewritten in falsifiable form**, e.g.:

> **H2′:** Under strictly equal retrieval-call and token budgets, gap-driven action selection achieves Budget-Normalized Evidence Coverage no worse than B9, with a detectable incremental gain over B10.
> **H3′:** Under an equal retrieval budget, evidence-state-driven retrieval improves evidence coverage *and* end-to-end answer quality relative to B9 — and the two are measured separately (§2.4 below).

The awkward "no worse than" phrasing is the point: it forces the team to state, before running anything, which outcome counts as failure.

### 2.2 [P0] The primary endpoint is uncalibrated and may collide with a ceiling

§9.5 proposes Budget-Normalized Evidence Coverage as the candidate primary endpoint. The direction is right — it decouples retrieval from reasoning, which is exactly what §4.3 and §9.5 demand. But the document only says to "audit the quality, completeness, and reliability of gold evidence annotations" and does not consider whether the metric has usable **dynamic range** on the primary benchmark.

The arithmetic is concerning. BrowseComp-Plus averages **2.9 gold documents per query**. At that sparsity:

- Recall@K saturates very quickly as K grows.
- Per-query recall can only take a handful of discrete values (0, 1/3, 2/3, 1 for a 3-gold query), so the variance structure is unusual and the effective sample size is well below the nominal 830.
- If B3 (Hybrid + Reranker) already achieves ≥0.85 gold recall at K = 10–20 — a plausible outcome at this gold density — the entire improvement space is 0.1–0.2, at or below the noise floor.

This must be measured **before** any baseline is formally run, and it is cheap: sweep K ∈ {5, 10, 20, 50, 100} with B1 and B3 on a fixed sample, plot the gold-recall curve, and report where the headroom is.

**Decision rule to write into the spec:**

| Observation at K = 10 | Consequence |
|---|---|
| B3 gold recall < 0.60 | Coverage is a viable primary endpoint |
| B3 gold recall 0.60–0.85 | Primary endpoint must become **budget-to-full-coverage** ("fraction of queries reaching complete gold coverage under ≤ N retrieval calls"), which uses the ceiling correctly rather than fighting it |
| B3 gold recall > 0.85 | Coverage cannot carry the paper. Pivot the primary endpoint to **efficiency** (retrieval calls / tokens to reach full coverage) and move the hypothesis-testing weight to MuSiQue, where hop dependencies create genuine headroom |

**Related: the two core benchmarks play different roles and the document does not say so.** BCP and MuSiQue are listed as co-equal "core research benchmarks" (§5.7), but they answer different questions:

- **BCP** — retrieval over a large, flat, hard-negative-rich corpus. Tests coverage and efficiency under distractor pressure.
- **MuSiQue** — 2–4 hop questions with explicit supporting-fact decomposition. Its hop structure lets you compute something BCP cannot: **whether a hop-3 fact was missed because hop-1 evidence was never acquired** — i.e. it directly tests *gap propagation*, which is the core claim of the Gap Detector.

§4.3 rightly forbids aggregating scores across retrieval environments. The same discipline should apply across benchmarks: state which hypothesis each benchmark is responsible for testing, and never average them.

### 2.3 [P1] The contribution definition is four design choices and one finding

§6.1 lists five candidate contributions:

1. Explicit structured Evidence State
2. Measurable Evidence Gap Detection
3. Gap-driven retrieval action selection
4. Budget-aware retrieval and stopping policy
5. Experimentally demonstrated incremental value over strong agentic baselines

**Items 1–4 are design choices, not findings.** They describe what ESAR *is*, not what the project will have *shown*. A reviewer will grant all four and still reject the paper. The contribution rests entirely on item 5.

Two consequences follow, and neither is currently reflected in the document:

**(a) The ablation design is wrong in shape.** §8 enumerates seven symmetric variants (ESAR-full, No-State, No-Gap, No-Plan, Fixed-Budget, No-Source, No-Stop). This treats the components as equally load-bearing. They are not. **No-State and No-Gap are the decisive ablations** — they test the central claim that a structured state and a gap signal matter at all. The other five are incremental refinements that only become interesting if the first two show an effect. Seven variants are also not executable in the Phase 1 schedule (§3 below). Prioritise: run No-State and No-Gap first; run the rest only if the Phase 1 gate passes and Phase 2 has budget.

**(b) The ablation as specified does not distinguish ESAR from B9.** "No-State" removes the structured state — but if that variant is just B9 with extra scaffolding, the ablation and the B9 baseline are measuring the same thing twice. Decide which one is the canonical contrast and make the other a replication. My recommendation: **B9 is the scientific contrast** (it is the honest, strong, fair comparison), and **No-State is the internal ablation** that isolates *why* structure helps. They should share an implementation, differing only in a config flag, so the results are directly comparable.

### 2.4 [P1] The statistical plan omits MDE, and the retrieval/reasoning decoupling is under-specified

§10 is methodologically sound — paired bootstrap CIs, paired tests, Holm correction, hop stratification, sensitivity analysis, per-query retention. Two things are missing.

**(a) No power / minimum-detectable-effect analysis.** With 830 queries fixed, and Holm correction across what could easily be 7 variants × 3 benchmarks = 21 comparisons, the MDE for a paired difference will be substantially larger than an uncorrected one. If the MDE is, say, 3 points and ESAR's realistic gain is 2 points, **the experiment cannot detect its own hypothesis** — and this would only be discovered in Week 6, under §11's "Review the experimental budget and reproducibility."

This should be estimated in **Week 3**, not Week 6. The estimation itself is cheap: simulate paired differences on synthetic per-query data at the observed variance, apply the planned correction, and report the MDE at α = 0.05 with the planned correction. Half a day of work that determines whether the design is viable.

It also has a direct design consequence: **cut the number of comparisons**. Fewer ablations, fewer benchmarks per hypothesis, one pre-registered primary endpoint per benchmark.

**(b) "Measure retrieval and reasoning separately" is stated but not operationalised.** §9.5 says:

> "retrieving evidence and generating a correct answer are different outcomes. Both must be measured independently."

This is the most valuable sentence in §9. The correct operationalisation is a **2×2 contingency table per query**, not two separate scalar metrics:

|  | Answer correct | Answer incorrect |
|---|---|---|
| **All gold evidence retrieved** | Reasoning success | **Retrieval succeeded, reasoning failed** |
| **Gold evidence incomplete** | **Retrieval failed, answer guessed right** | Double failure |

The cell that ESAR is supposed to improve is **retrieval complete + answer wrong** → **retrieval complete + answer correct**. If ESAR instead inflates the bottom-left cell (guessing) while leaving the top-right cell unchanged, it has improved *retrieval volume* without improving *reasoning* — exactly the deduplication failure mode of §2.1.

This table should be the **headline figure** of the Week 5 pilot report. The document does not require it.

**(c) Unstated publication risk: LLM-judge noise.** BrowseComp-Plus judges accuracy with GPT-4.1. Judge disagreement on 830 queries typically runs 2–5%. Against a 2-point effect, that is fatal. **Make the primary endpoint programmatic** (gold recall, retrieval calls, token counts, budget-to-full-coverage) and restrict LLM judges to secondary metrics, with judge-agreement reported alongside.

---

## 3. Phase 1 schedule feasibility

The six-week sequence (literature → dataset audit → specification → baselines → pilot → feasibility review) is logically correct. Four issues:

### 3.1 [P0] Week 5's pilot cannot produce its central conclusion without B9/B10

If B9 and B10 are added, Week 4's "five baselines" becomes seven. A realistic re-allocation:

- **Week 4:** B0–B3 only (Long-context, BM25, Dense, Hybrid+Reranker), fully reproducible with per-query logging.
- **Week 5 (first half):** B4–B7 (Decomposition, IRCoT), B9 (strong agent — needs the same tool interface as B3, so it is cheap once B3 exists).
- **Week 5 (one morning):** B10 (dedup blacklist).
- **Week 5 (second half):** the actual pilot and the 2×2 table.

This is the only ordering in which the Week 5 report can state the finding that matters: *ESAR-minus-B10*, not *ESAR-minus-B7*.

### 3.2 [P1] Baseline architecture is sequenced too late

§15 places "Baseline Architecture" (Task 4) after "Dataset Feasibility Audit" (Task 2), and separate from baseline implementation. But Week 4 requires five reproducible baselines in one week, which is only possible if the adapter interfaces are already stable.

**Recommendation:** promote the interface layer to immediately after repository initialisation, and build it against B1/B2 first as the minimal vertical slice. Extend it in Week 3 once the specification is written. The current ordering guarantees that Week 4 will be spent refactoring interfaces rather than implementing baselines.

### 3.3 [P1] The pilot sample has no selection rule, and is not frozen

§11 Week 5 says "select a small, fixed pilot evaluation subset" without stating how. An unfrozen pilot subset invites post-hoc selection — the classic route to a p-hacking artifact.

**Recommendation:** define the sampling rule (stratified by hop count for MuSiQue; by evidence count and difficulty for BCP), fix the random seed, and **freeze the sample list in the repository in Week 3**, before any baseline is run. Record the sample file hash in the pilot report.

### 3.4 [P2] Gate 2 conflates two different reproducibility costs

§12 Gate 2 reads "at least two reproducible core benchmarks are available with usable evidence-level annotations." BCP and MuSiQue have very different reproduction costs: BCP requires decoding obfuscated fields, building a 2.78 GB index, and judging with an external model; MuSiQue requires parsing supporting-fact decompositions and validating hop structure. These should be **separate gate checks** with separate evidence, so a partial pass is visible.

### 3.5 [P2] B0 (Long-context LLM) has no stated corpus

The LongBench v2 question — "does adaptive retrieval beat simply giving the model a large context window?" — is a good control, but §7 does not say what B0 is fed. On BCP, the corpus is 100K documents; no context window holds it. B0 as specified is only meaningful on MuSiQue/HotpotQA (paragraph-level) or on a *retrieved* subset (which is no longer a no-retrieval control). Define B0's input explicitly or it will be run three different ways by three people.

---

## 4. Repository structure

The repository is currently empty, so §13 is a paper design. Four comments:

1. **`methods/esar/` is over-structured for Phase 1.** Six subpackages (query_planner, evidence_state, gap_detector, retrieval_policy, stopping_policy, synthesis) presuppose the architecture that §14.3 explicitly forbids building early. Recommend: during Phase 1, keep only `methods/esar/README.md` and `methods/esar/evidence_state/schema.py` (schema definition and validation, **no logic**). Create the rest after Gate 4.

2. **The experiment-logging schema is missing, and it is the highest-value Week 1 artifact.** §14.1 requires eight categories of metadata per experiment, but no schema is defined. Without a shared schema defined *before* baselines are written, each baseline will invent its own log format, and Week 5's paired comparisons become impossible to compute without re-running everything. Define the per-query result record (fields, types, invariants) in Week 1 alongside the interface layer.

3. **`datasets/audit/` should split into `reports/` (human-readable) and `checks/` (re-runnable scripts).** A dataset integrity "report" that is hand-written prose goes stale the moment a file is re-downloaded. The checks must be executable and re-runnable, with the report generated from them.

4. **`configs/` needs a schema, not just a directory.** Same reasoning as (2): a config schema with validation is what makes "equivalent budget" auditable rather than aspirational.

---

## 5. What must not be lost in revision

Worth stating explicitly, because revision often discards the wrong things:

- §14.2 — separating product-track and research-track success criteria, and the sentence "Product feature completion must not be treated as evidence of academic contribution." Rare and correct.
- §14.4 — the explicit list of confounds (stronger LLM, more context, more retrieval calls, larger budget, better source access, manual curation). This is the sentence that implies B9; the revision should finish the thought by giving it a baseline ID.
- §4.3 — no cross-environment aggregation.
- §5.8 — the twelve-item dataset audit checklist, at appropriate granularity.
- §12 closing — a negative result is not an invalidation; investigate whether retrieval quality is the bottleneck.
- §11 Week 5 — "Do not interpret a small pilot as definitive evidence of superiority."

---

## 6. Verdict

| Dimension | Assessment |
|---|---|
| Research problem definition | **Strong.** The question is real, current, and correctly scoped to a constrained budget. |
| Literature grounding | **Adequate but unverified in two places.** TACER mispositioned; SC-RAG unread. Fixable in Week 1. |
| Hypothesis falsifiability | **Weak.** H2 is near-tautological; the decisive baseline is unnamed. **Blocking.** |
| Evaluation design | **At risk.** Primary endpoint may have no dynamic range on the primary benchmark; MDE unestimated. **Blocking.** |
| Baseline plan | **Good coverage, one fatal gap** (no strong-agent, no dedup control). |
| Ablation design | **Wrong shape** — symmetric where it should be prioritised. |
| Statistical plan | **Sound but incomplete** (no power analysis; decoupling not operationalised). |
| Scheduling | **Plausible**, with the B9/B10 re-allocation above. |
| Discipline and principles | **Excellent.** Preserve verbatim. |

**Gate 5 as currently specified cannot be answered, and the fix is not expensive.** Three changes — add B9 and B10 with explicit hypotheses; measure the endpoint's dynamic range before committing to it; estimate the MDE in Week 3 — convert Phase 1 from "many reproducible baselines and an unattributable improvement" into "a defensible yes/no on whether ESAR is worth six months." Everything else in this document is in good enough shape to proceed with.

See `REVISION_PROPOSAL.md` for the concrete edit list.
