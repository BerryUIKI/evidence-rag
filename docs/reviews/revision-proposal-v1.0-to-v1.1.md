# Revision Proposal — Writing Block v1.0 → v1.1

**Companion to:** `REVIEW.md`
**Purpose:** concrete, section-by-section edit list, with ready-to-paste replacement text where the wording matters.
**Ordering:** by blocking status, not by document order. Items marked **BLOCKING** must land before Week 1 starts.

**Status:** Parts A–E are **all applied** in `Research_RAG_Phase1_Handoff_v1.1.md`. Two inconsistencies were introduced by the edits themselves and fixed in the same pass (see the Adopted-deviation note at the end of Part A); three gates (3, 4, 5) were updated to remain consistent with the new baseline and ablation requirements.

---

## Part A — Blocking edits (do before Week 1)

### A1. §7 Baseline table — add B9 and B10 **[BLOCKING]**

Append two rows to the baseline table and renumber ESAR from B8 to B11:

| ID | Baseline | Purpose | Status |
|---|---|---|---|
| B0 | Long-context LLM | No-retrieval control | Existing |
| B1 | BM25 | Sparse retrieval | Existing |
| B2 | Dense Retrieval | Semantic retrieval | Existing |
| B3 | Hybrid + Reranker | Strong single-round RAG | Existing |
| B4 | Query Decomposition + Hybrid | Decomposed retrieval | Existing |
| B5 | IRCoT or equivalent | Iterative retrieval and reasoning | Existing |
| B6 | Self-RAG | Self-reflective retrieval | Existing |
| B7 | Fixed Iterative Retrieval | Fixed-round iterative control | Existing |
| **B9** | **Strong LLM Agent** | **Same model, tools, budget; natural-language scratchpad only; no structured Evidence State** | **New — decisive** |
| **B10** | **Trivial Dedup Agent** | **B9 + "never re-retrieve a seen docid" blacklist** | **New — decisive** |
| B11 | ESAR | Proposed method, after research validation | Renumbered from B8 |

**Note the deliberate gap — there is no B8.** Keep it that way and add a line to §7 explaining why:

> B8 is intentionally unassigned so that materials written against the pre-revision numbering cannot silently bind to the wrong baseline. ESAR is B11.

**Rationale to record in §7:**

> B7 (Fixed Iterative Retrieval) is an intentionally weak control: it retrieves a fixed number of rounds regardless of evidence sufficiency, so almost any adaptive policy will beat it. Winning against B7 establishes that adaptivity is better than no adaptivity, not that a *structured Evidence State* is better than an unstructured one. B9 is the control that isolates structure; B10 is the control that isolates the trivial baseline any implementation gets for free.

### A2. §7.1 — promote the decisive comparison from parenthesis to requirement **[BLOCKING]**

Replace the current single-sentence treatment with:

> **7.1.1 The decisive comparison**
>
> ESAR vs. a strong LLM-based retrieval agent using the same underlying model, the same retriever and reranker, the same context window, the same tool set and source metadata, and an equivalent retrieval budget (B9).
>
> **7.1.2 The trivial comparison**
>
> ESAR vs. B9 augmented with a single deduplication rule (B10). B10 is deliberately minimal: it maintains the set of docids already returned and excludes them from subsequent retrieval. It requires no LLM calls, no planner, and no state schema.
>
> **7.1.3 Reporting requirement**
>
> Every ESAR result must be reported as a triple difference against B7, B9, and B10. A result reported only against B7 is not a research result and must not appear in a gate report.

### A3. §2.3 — rewrite H1–H3 in falsifiable form **[BLOCKING]**

Replace H1–H3 with:

> **H1′ — Evidence-State Awareness (falsifiable form)**
> Under an equivalent retrieval budget, an agent maintaining a structured, machine-readable Evidence State achieves higher Budget-Normalized Evidence Coverage than an agent with an equivalent-sized natural-language scratchpad (B9), with the difference exceeding the pre-registered minimum detectable effect.
>
> **H2′ — Gap-Driven Retrieval (falsifiable form)**
> Under strictly equal retrieval-call and token budgets, gap-driven action selection (ESAR) achieves Budget-Normalized Evidence Coverage at least as high as B9 and higher than B10. *"At least as high as B9" is the non-tautological clause: it allows for the possibility that structure costs enough overhead to be a wash.*
>
> **H3′ — Budget-Aware Planning (falsifiable form)**
> Under an equal retrieval budget, evidence-state-driven retrieval improves evidence coverage **and** end-to-end answer quality relative to B9, with the two outcomes measured independently according to the 2×2 design in §9.6 (new).

H4 is unchanged. The language "does not necessarily imply" / "can outperform" must not survive into v1.1 in any hypothesis statement.

### A4. §5.9 — correct the ClimbMix figure and framing **[BLOCKING]** (cheap, prevents embarrassment)

Replace the current §5.9 §2–3 paragraphs with:

> A 2026 projection study (CMASS) maps BrowseComp-Plus onto ClimbMix, a pre-training corpus of approximately 553M documents / 400B tokens assembled independently of the benchmark questions. After grounding, answer-uniqueness, set-completeness verification, agent audits, and human review, **v2 retains 80 of the 830 BrowseComp-Plus questions** (11,450 qrels); v1 of the same work reported 57.
>
> Excluded questions fail for reasons including missing corpus evidence, unresolved alternative answers, conflicting evidence, and audit failure. This is strong evidence that BrowseComp-Plus queries are tightly bound to their curated corpus, and that its scores should not be interpreted as evidence of open-Web generalization.
>
> Treat the CMASS projection as a **constructive alternative benchmark**, not merely a critique: it is usable as a generalization stress test provided its own construction pipeline is independently reviewed.
>
> Reference: https://arxiv.org/abs/2608.20317

**Do not** describe the paper as a "bias study"; its own framing is a projection-and-verification pipeline. Citing a paper for a claim it does not make is the fastest way to lose a reader's trust in the rest of the document.

### A5. §3 in §15 / §11 Week 2 — add the endpoint dynamic-range measurement **[BLOCKING]**

Insert as a required Week 2 task:

> **Week 2 Task 7 — Endpoint dynamic-range calibration**
>
> Before committing to a primary endpoint, measure whether it has usable headroom.
>
> 1. Sample a fixed 150-query subset per benchmark using the frozen sampling rule (§3.3 of this proposal).
> 2. Run B1 (BM25) and B3 (Hybrid + Reranker) at K ∈ {5, 10, 20, 50, 100}.
> 3. Report gold evidence recall and nDCG@10 per K, with per-query distributions (not just means) and the fraction of queries already at 1.0 recall at K = 10.
> 4. Report the discrete recall distribution (BCP averages 2.9 gold docs, so per-query recall takes only a few values) and the implied effective sample size.
>
> **Decision gate before Week 3:**
>
> | B3 gold recall at K = 10 | Primary endpoint |
> |---|---|
> | < 0.60 | Budget-Normalized Evidence Coverage |
> | 0.60 – 0.85 | Budget-to-Full-Coverage ("fraction of queries reaching complete gold coverage within ≤ N retrieval calls") |
> | > 0.85 | Efficiency (retrieval calls / tokens to reach full coverage); move hypothesis-testing weight to MuSiQue |
>
> Deliverable: `Dataset_Audit_v1.md` §Endpoint Calibration, plus `reports/endpoint_calibration.{md,json}` and the underlying per-query records.

This single task determines whether Phase 1 can answer its own Gate 5. Without it, Week 6 discovers either (a) no headroom, or (b) that the endpoint was chosen by taste.

### Adopted-deviation note — changes applied in v1.1 beyond this list

Two edits were made while applying Part A, because leaving them out would have left v1.1 internally inconsistent:

1. **§2.3 H4 rewritten.** The A3 preamble states that "may generalize" phrasing is rejected, but H4 still read "may generalize" — a self-contradiction introduced by A3 itself. H4 now carries a deferred falsification condition (to be written before the later phase begins, specifying an effect-size floor) and is marked as not tested in Phase 1. No change to Phase 1 scope.

2. **§12 Gate 5 restated.** A1 and A2 make B9/B10 mandatory for reporting, but Gate 5 still only required "improvement under equivalent budgets" — so a pilot could satisfy Gate 5 while violating §7.1.3. Gate 5 now enumerates four required contents, and is explicitly failed by a B7-only comparison.

3. **Minor factual corrections carried alongside A4:** §5.5 FACT dimensions corrected (Citation Accuracy / Effective Citations, plus overall — not "retrieval and citation reliability"); §5.4 AgenticRAGTracer now leads with the 22.6% EM finding; §5.1 gains the obfuscation operational note and the code repository link; §5.8 gains a thirteenth audit item (decodability and identifier mapping); §9.1 gains the benchmark-native metric vocabulary note.

These were listed in Part E as text-level corrections. They were cheap, factual, and would have been flagged again in review, so they went in with v1.1 rather than being deferred.

---

## Part B — High-priority edits (land in Week 1–3)

### B1. §6.1 — correct the TACER positioning

Replace the TACER description with:

> **Safe Adaptive Context / TACER — post-retrieval context control**
>
> TACER uses retrieval-side signals together with an **evidence-coverage signal** to route between compact evidence and broader context, with the objective of token efficiency. Across five datasets and two generators it retains 99.4% of Fixed Top-10 F1 at 60.4% token reduction (TACER); Safe Adaptive Context retains 99.8% at 55.0%.
>
> **Overlap to be addressed explicitly:** TACER's decision input includes evidence coverage, and its output is "expend more context or not." This occupies the same functional position as ESAR's Gap Detector followed by Adaptive Retrieval Policy. Any claim that ESAR is novel for "using evidence coverage to decide whether to expand" is false.
>
> **The defensible distinction** is a matter of timing and action space, not of signal:
> - TACER decides **after** retrieval, within an already-retrieved set, how much enters the prompt. One decision point. No new query is issued.
> - ESAR decides **before** retrieval, from the evidence state, what to retrieve next. Multiple rounds. The action space includes query rewriting, scope broadening, independent-source search, and contradiction investigation.
>
> Whether this distinction produces measurable improvement is exactly what B9 is designed to test. It must not be asserted in the introduction.

### B2. §6.1 — SC-RAG: handle by containment, not by waiting

*Originally this item required reading SC-RAG in full before Gate 1. That proved impossible — see the note below — and the item was rewritten.*

> **Status: full text unobtainable.** Closed access at `10.1016/j.ipm.2025.104369`; publisher page returns HTTP 403 to automated access; no abstract in OpenAlex or Semantic Scholar; no open-access copy in either index. The paper cannot be read during Phase 1 and the schedule must not assume it will be.
>
> **Handle by containment:**
> 1. No priority claim over SC-RAG, explicit or implied, in any document.
> 2. The contribution rests on item 5 of §6.1 (experimentally demonstrated incremental value over strong agentic baselines), which is testable regardless of SC-RAG's internals. Only a *novelty* claim is blocked, and a novelty claim was never the plan.
> 3. SC-RAG is cited at title level, with unknown cells marked unknown. It is not characterised or contrasted mechanism-by-mechanism.
> 4. Gate 1 is decidable without it.
> 5. Accepted risk: if SC-RAG already implements a structured evidence state with gap-driven retrieval, the novelty framing must be rewritten after the fact. That is an introduction edit, not a redesign.

**What changed and why.** The original B2 made a Gate 1 pass contingent on obtaining a closed-access paper. That makes the gate a function of institutional access rather than of research quality, and it blocks Phase 1 indefinitely — the exact failure mode the gate system exists to prevent. Containment bounds the risk (an introduction rewrite) and lets the six-week schedule proceed. The residual risk is real but small, and it is named in the document rather than hidden.

### B3. §8 — reorder ablations by evidential weight

Replace the current flat table with a prioritised one:

**Tier 1 — run in Phase 1 (decisive):**

| Variant | Removed Component | What it establishes |
|---|---|---|
| ESAR-full | None | Reference |
| No-State | Structured Evidence State (= B9, shared implementation) | Whether structure matters at all |
| No-Gap | Evidence Gap Detector | Whether gap signal drives the gain, or generic adaptivity does |

**Tier 2 — run only after Gate 4, if Phase 2 has budget:**

| Variant | Removed Component | What it establishes |
|---|---|---|
| No-Plan | Dynamic retrieval planning | Marginal value of action selection over fixed adaptivity |
| Fixed-Budget | Adaptive budget allocation | Whether allocation, not selection, is doing the work |
| No-Source | Source coverage tracking | Whether diversity tracking contributes |
| No-Stop | Adaptive stopping policy | Whether stopping is the mechanism — *note: overlaps the B10 finding; interpret jointly* |

**Two structural notes:**

1. **No-State and B9 should share one implementation, differing by a config flag.** Otherwise the ablation and the baseline drift apart and the comparison is confounded by two codebases.
2. **No-Stop and B10 are measuring related things** (B10's dedup behaviour changes when the agent stops). If B10 already captures most of the gain, expect No-Stop to be uninformative. Report them together.

### B4. §10 — add MDE / power analysis, move it to Week 3

Insert as §10.1:

> **10.1 Minimum detectable effect (pre-registration requirement)**
>
> Before running the Week 5 pilot, estimate the smallest paired difference the design can detect.
>
> 1. Fix the comparison count: primary endpoint × benchmarks × Tier-1 variants. Write the number down.
> 2. Simulate paired per-query differences at the variance observed in the Week 2 calibration run (or a plausible prior if unavailable).
> 3. Apply the planned paired test and Holm correction.
> 4. Report MDE at α = 0.05 with 80% power, in the endpoint's native units.
> 5. **If the MDE exceeds the effect size the method can plausibly produce, the design must be changed before any experiment runs** — by reducing comparison count, increasing N, or changing the endpoint.
>
> This is a half-day of work in Week 3. Discovering it in Week 6 wastes a scheduled week.

### B5. §9.5 — add §9.6 as the 2×2 outcome design

> **9.6 Retrieval/reasoning decoupling (required reporting form)**
>
> The claim in §9.5 that retrieval success and answer correctness are distinct outcomes must be operationalised, not merely stated. Every evaluated query is assigned to one cell of:
>
> |  | Answer correct | Answer incorrect |
> |---|---|---|
> | **All gold evidence retrieved** | Reasoning success | **Retrieval success, reasoning failure** |
> | **Gold evidence incomplete** | **Retrieval failure, correct answer guessed** | Double failure |
>
> **The target cell** is *retrieval success, reasoning failure* → *reasoning success*. If ESAR increases the bottom-left cell instead, it has improved retrieval volume without improving reasoning, and the contribution is a deduplication effect.
>
> This table is the **headline figure of the Week 5 pilot report** and must be reported per benchmark, separately.
>
> Secondary requirement: report LLM-judge agreement rate alongside any judge-derived metric. Primary endpoints should be programmatic (gold recall, retrieval calls, token counts, budget-to-full-coverage) wherever possible; against a 2-point effect, 2–5% judge noise is not acceptable.

---

## Part C — Medium-priority edits

### C1. §11 / §15 — re-sequence the implementation

Replace the Week 4 target list. New sequencing:

| When | What | Why |
|---|---|---|
| Week 1 (parallel with lit review) | Interface layer: dataset adapter, corpus adapter, retriever interface, LLM interface, **per-query result schema**, config schema | Without a shared log schema, Week 5 paired comparison is impossible without re-running everything |
| Week 4 | B0–B3 only, fully reproducible, with per-query logging | Vertical slice; establishes the pipeline |
| Week 5 first half | B4–B7, then B9 (cheap once B3's tool interface exists) | Iterative baselines and the decisive agent control |
| Week 5, one morning | B10 | A docid blacklist; no LLM calls, no planner |
| Week 5 second half | Pilot + 2×2 table + difference vs B7/B9/B10 | The actual finding |

**Move §15 Task 4 (Baseline Architecture) to immediately after Task 1.** As written, it follows the dataset audit and is separate from implementation, which guarantees Week 4 becomes interface refactoring rather than baseline work.

### C2. §11 Week 5 — freeze the pilot sample in Week 3

Add to §11 Week 3 deliverables:

> - `pilot_sample.json` — the frozen pilot subset, with:
>   - sampling rule (stratified by hop count for MuSiQue; by evidence-document count for BCP)
>   - random seed
>   - SHA-256 of the file, recorded in `Pilot_Experiment_Report.md`
>
> The sample must not be modified after Week 3. Any change must be documented in the decision log with a reason.

An unfrozen pilot subset invites post-hoc selection, which is indistinguishable from p-hacking in the final report.

### C3. §12 Gate 2 — split into two checks

> **Gate 2a — BrowseComp-Plus reproducible:** decoded fields verified; docid→corpus mapping validated at 100% on a sample; 2.78 GB index buildable from documented steps; official metric names and evaluation harness in use.
>
> **Gate 2b — MuSiQue reproducible:** supporting-fact decompositions parsed and validated; 2/3/4-hop distribution reported; unanswerable (contrast) questions correctly excluded from answer-EM evaluation.
>
> These have very different reproduction costs and must be evidenced separately.

### C4. §7 — define B0's input

Add:

> B0 (Long-context LLM) requires an explicit input specification:
> - On **MuSiQue / HotpotQA**: the full set of paragraphs for the question (these are curated, bounded sets).
> - On **BrowseComp-Plus**: B0 is *not defined* as a no-retrieval control, because no context window holds 100K documents. If a long-context comparison is wanted for BCP, it must be a *retrieved-subset* control and labelled as such — it is then no longer a no-retrieval baseline.

Without this, three people will implement B0 three ways.

---

## Part D — Repository structure adjustments (§13)

1. **Reduce `methods/esar/` for Phase 1** to:
   ```
   methods/esar/
   ├── README.md                # what ESAR is, what is not yet built
   └── evidence_state/
       └── schema.py            # schema definition + validation ONLY, no logic
   ```
   Create `query_planner/`, `gap_detector/`, `retrieval_policy/`, `stopping_policy/`, `synthesis/` **after Gate 4**, not before. The current six-way split presupposes the architecture that §14.3 forbids building early.

2. **Split `datasets/audit/`:**
   ```
   datasets/audit/
   ├── checks/          # executable, re-runnable validation scripts
   └── reports/         # generated from checks/ output; never hand-edited
   ```
   A hand-written integrity report goes stale the moment a file is re-downloaded.

3. **Add `configs/schema.json`** and a validator in Week 1. §14.1 lists eight required metadata categories; without a machine-checkable schema, "equivalent budget" is an aspiration rather than a verified property.

4. **Add `schemas/per_query_result.json`** in Week 1. This is the highest-leverage Week 1 artifact: it is what makes Phase 1's results comparable, and it costs hours rather than weeks to define.

5. **Add `DECISIONS.md`** (mentioned in §15 Task 1 as "project decision log" but not given a path). Every deviation from this specification — including any change to the pilot sample, endpoint, or comparison count — is recorded there with date, reason, and what it invalidates.

---

## Part E — Text-level corrections

| § | Current text | Correction |
|---|---|---|
| 5.9 | "only 57 of the original 830 queries passed strict validation" | v2 retains **80**; v1 reported 57. See A4. |
| 5.9 | "raises concerns about BrowseComp-Plus query-corpus construction bias" | The paper's own framing is a projection-and-verification pipeline, not a bias study. See A4. |
| 5.5 | "FACT evaluates retrieval and citation reliability" | FACT reports **Citation Accuracy** and **Effective Citations** (plus overall). RACE covers Comprehensiveness / Depth / Instruction-Following / Readability. |
| 5.4 | "Approximately 1,305 samples" as the headline | Lead with **GPT-5 at 22.6% EM on the hardest subset**, and cite premature termination / over-retrieval as the dominant failure modes. That is the argument; the count is not. Move to §2.2. |
| 9.5 | "audit the quality, completeness, and reliability of gold evidence annotations" | Necessary but insufficient. Add dynamic-range calibration (A5). |
| 14.1 | eight metadata categories, no schema | Add `configs/schema.json` + validator (D3) |
| 2.3 | "can outperform" / "may generalize" | Replace with falsifiable forms (A3) |

---

## Part F — Acceptance checklist for v1.1

The revision is complete when every item is checkable by a reader who was not in the conversation:

- [ ] B9 and B10 appear in the baseline table with stated purposes (A1)
- [ ] §7.1 requires every ESAR result to be reported vs B7, B9, and B10 (A2)
- [ ] H1–H3 are stated in falsifiable form with a stated failure condition (A3)
- [ ] ClimbMix figure is 80/830 (v2), 57 noted as v1 (A4)
- [ ] Week 2 includes endpoint dynamic-range calibration with the three-way decision table (A5)
- [ ] TACER is described as post-retrieval context control, and the distinction is timing/action-space (B1)
- [x] SC-RAG handled by containment: no priority claim, unknown cells marked, Gate 1 decidable (B2)
- [ ] Ablations are tiered, with No-State sharing an implementation with B9 (B3)
- [ ] §10.1 requires MDE estimation in Week 3 before any experiment runs (B4)
- [ ] §9.6 defines the 2×2 and names it the pilot's headline figure (B5)
- [ ] Week 4 is B0–B3 only; B9/B10 land in Week 5 (C1)
- [ ] `pilot_sample.json` is frozen in Week 3 with seed and hash (C2)
- [ ] Gate 2 is split into 2a (BCP) and 2b (MuSiQue) (C3)
- [ ] B0's input is specified per benchmark (C4)
- [ ] `methods/esar/` is reduced to README + schema (D1)
- [ ] `schemas/per_query_result.json` exists (D4)

**Estimated cost of the revision:** 2–3 hours of document editing, plus half a day of engineering for the Week 2 calibration run and half a day for the Week 3 MDE simulation. Against the alternative — a Phase 1 gate report that concludes "we observe a gain but cannot attribute it" — this is the cheapest insurance available.

---

## Status of this checklist — applied in v1.1

All seventeen items are applied. Mapping from checklist item to the section of `Research_RAG_Phase1_Handoff_v1.1.md` where it landed:

| Checklist item | Landed in |
|---|---|
| B9 and B10 appear in the baseline table | §7 |
| §7.1 requires reporting vs B7, B9, B10 | §7.1.1–7.1.3 |
| H1–H3 falsifiable with failure conditions | §2.3 (H1′–H3′); H4 also rewritten |
| ClimbMix figure is 80/830 | §5.9 |
| Endpoint calibration with three-way decision table | §11 Week 2, Task 7 |
| TACER as post-retrieval context control | §6.1, with comparison table |
| SC-RAG handled by containment | §6.1 and Gate 1 |
| Ablations tiered, No-State shares B9's implementation | §8 |
| MDE required in Week 3 | §10.1; pre-registration in §10.2 |
| 2×2 named as the pilot's headline figure | §9.6 and §11 Week 5, task 8 |
| Week 4 is B0–B3; B9/B10 in Week 5 | §11 Week 4–5 and §15 Task 5 |
| Pilot sample frozen in Week 3 with seed and hash | §11 Week 3, Task 9 |
| Gate 2 split into 2a and 2b | §12 Gate 2 |
| B0's input specified per benchmark | §7.2 |
| `methods/esar/` reduced to README + schema | §13 |
| `schemas/per_query_result.json` exists | §13 |

Two items beyond the original checklist were added while applying it, because the edits created dependencies the checklist did not anticipate:

- **§12 Gate 3 split (3a pipeline / 3b controls) and Gate 4 tightened** (No-State must be derivable by a config flag). A1/A2 and B3 require these; the gates had not been updated to match, which would have allowed a Gate 3 pass with no B9 or B10 present.
- **§10.3 per-query retention made concrete** — the v1.0 sentence "all experiments must retain per-query results" was a requirement with no content. It now names the fields, which is also what makes `schemas/per_query_result.json` (D4) verifiable rather than nominal.

