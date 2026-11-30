# Evaluation protocol v1 (provisional)

**Status:** provisional pending the Week 2 calibration, which selects the primary
endpoint. Everything except the endpoint selection is fixed.

**Authority:** SPEC §9, §10, §10.1, §10.2. This document is the
`Evaluation_Protocol_v1.md` deliverable of SPEC §11 Week 3, with the operational
detail the spec leaves open.

---

## 1. What is measured, and in what order of authority

Three families, never combined into one score:

| Family | Metrics | Authority |
|---|---|---|
| **Coverage** | `gold_relative_coverage`, complete-coverage indicator | Primary endpoint (selected in Week 2) |
| **Correctness** | Exact match / F1 / judged accuracy, with `judge_type` recorded | Independent; never derived from coverage |
| **Efficiency** | Retrieval calls, tokens, latency, cost | Reported alongside, per SPEC §9.4 |

The prohibition on combining them is SPEC §9.6's. A combined score cannot
distinguish a retrieval improvement from a reasoning improvement, and that
distinction is the entire question.

---

## 2. Metric definitions

Every formula is written against fields in `schemas/per_query_result.json`, so
each is computable from stored records without re-running.

### 2.1 `gold_relative_coverage`

```
coverage(q) = |gold_docids(q) ∩ final_docids(q)| / |gold_docids(q)|
```

| | |
|---|---|
| Fields | `evidence.gold_docids`, `retrieval.final_docids` |
| Undefined when | `evidence.gold_available == false` — record excluded from coverage comparisons, **not scored 0** |
| Per-query distribution | Reported alongside the mean, always |

**This metric has a precedent, and it should be cited rather than presented as a
design choice.** IRCoT (ACL 2023, §4 footnote 7) rejects Recall@k and Precision@k
for the same situation this protocol faces, for the same reason:

> "the total number of reasoning steps varies for questions … the total number of
> retrieved paragraphs also varies (even though capped at 15). This makes
> Recall@k, Precision@k, etc., also not applicable as metrics for any given k."

Their substitute is exactly `gold_relative_coverage`: cap every system at a fixed
pool and measure gold recall within what was actually retrieved. See
`notes/ircot.md` §5.

The argument in `endpoint_decision_gate.md` — that a per-k metric has no headroom
on a saturated baseline — is a second, independent reason. The first is that a
per-k metric is **undefined** when conditions retrieve different amounts, which
they do by construction.

**The distribution report is mandatory, not optional.** With about 2.9 gold
documents per query, per-query coverage takes only a few discrete values. A mean
alone conceals whether a condition improved a few queries substantially or many
queries slightly, and those are different results.

### 2.2 `complete_coverage` (boolean)

```
complete(q) = (gold_docids(q) ⊆ final_docids(q))
```

**Gold, not evidence.** BrowseComp-Plus supplies both `gold_docs` and
`evidence_docs`, and the Week 2 audit established that `gold_docs` is a **strict
subset of `evidence_docs`** — overlap 1.0 on all 138 records checked
(`datasets/audit/reports/BCP_Decode_Report.md`). "Complete coverage" therefore has
two possible meanings with different difficulty, and only the gold reading is used
anywhere in this project. The function above is named `complete(gold…)` for that
reason; do not paraphrase it as "complete evidence coverage".

Required by the middle and high bands of the Week 2 endpoint decision
(`endpoint_decision_gate.md`).

### 2.3 Budget-to-full-coverage (candidate endpoint)

```
btfc(q) = min n such that the first n retrieval events cover gold_docids(q)
        = ∞ if gold never fully covered
```

Aggregate is the fraction of queries with `btfc(q) ≤ N` for a stated `N`.
This is the endpoint the 0.60–0.85 calibration band selects, because it uses the
ceiling correctly instead of fighting it.

### 2.4 Duplicate retrieval rate

```
duplicate_rate(q) = 1 - |∪ new docids| / |all returned docids across events|
```

| | |
|---|---|
| Fields | `retrieval.events[].returned_docids` |
| Why not `final_docids` | `final_docids` is deduplicated, so the metric would always be 0 |
| Why it matters | It is the metric that decides whether B10 already explains ESAR's gain (SPEC §7) |

### 2.5 Gap resolution rate

```
gap_resolution_rate = |gaps closed during the run| / |gaps ever opened|
```

| | |
|---|---|
| Source | The evidence state's `unresolved_gaps`, tracked across steps |
| Caveat | **Self-assessed.** A gap is "closed" when the state says so, which is not the same as it being closed. Reported as a diagnostic, never as evidence of coverage |
| Binding | This is the same hazard as `source_coverage` — see `terminology.md` |

### 2.6 Answer correctness

| | |
|---|---|
| Fields | `judgement.correct`, `judgement.judge_type`, `judgement.judge_id` |
| Preferred | `judge_type: programmatic` where the benchmark permits |
| Where judged | BrowseComp-Plus judges with GPT-4.1 per its own protocol |
| Required alongside | **Judge agreement rate** on a hand-labelled audit sample |

**The judge-noise requirement** (SPEC §9.6): against a 2-point effect, 2–5%
disagreement is fatal. Any table reporting an LLM-judged correctness difference
below 5 points must show the agreement rate next to it, or the difference is not
interpretable.

Suggested audit sample: 100 queries stratified across conditions, hand-labelled
once, agreement reported as a single number per judge.

---

## 3. The 2×2 outcome table

Per SPEC §9.6, this is the headline figure of the pilot report, per benchmark,
separately.

|  | Answer correct | Answer incorrect |
|---|---|---|
| **All gold retrieved** | Reasoning success | **Retrieval success, reasoning failure** |
| **Gold incomplete** | **Retrieval failure, answer guessed** | Double failure |

Cell assignment is mechanical from stored fields:

| Cell | Condition |
|---|---|
| top-left | `complete(q)` and `judgement.correct` |
| top-right | `complete(q)` and not `judgement.correct` |
| bottom-left | not `complete(q)` and `judgement.correct` |
| bottom-right | not `complete(q)` and not `judgement.correct` |

**Report cell counts, not only proportions.** A move between two cells holding
12 and 8 queries is not the same finding as a move between two cells holding 120
and 80, and only counts let a reader tell.

**The failure signature to watch:** bottom-right → bottom-left movement with the
top-right cell unchanged. That is a condition retrieving no more gold evidence
but guessing correctly more often — a long-context or prompt-following effect,
not a retrieval effect. SPEC §9.6 defines it; this table is how it is caught.

---

## 4. Comparison structure

### 4.1 What is compared

Per hypotheses.md, the planned comparison count is **12**:

- 3 hypotheses × 2 benchmarks × 2 Tier-1 ablations.

Plus the reference comparisons against B5, B7 and B9, which are reported but not
counted as hypothesis tests — **the distinction has to be stated in the report**,
or the table inflates the effective comparison count and the MDE no longer
covers it.

### 4.2 Stratification

Per SPEC §10, results are also reported stratified by hop count:

| Benchmark | Stratification |
|---|---|
| MuSiQue | 2-hop, 3-hop, 4-hop (`query.hop_count`) |
| BrowseComp-Plus | `hop_count` is null; stratify by gold-document count instead, and say so |

**A stratified result with fewer than 30 queries in a stratum is reported as
descriptive, not as a test.** MuSiQue-Ans has enough 2-hop and 3-hop questions;
4-hop is thinner and the report must say which strata support inference.

### 4.3 What is never done

| Prohibited | Source | Why |
|---|---|---|
| Pooling across benchmarks | SPEC §4.3, §5.7 | Conceals environment-specific differences |
| Reporting only against B7 | SPEC §7.1.3 | Not a research result |
| Combining coverage and correctness into one number | SPEC §9.6 | Destroys the distinction the project exists to make |
| Reporting a difference without its MDE | SPEC §10.1, Gate 5 | A null and an underpowered design look identical |

---

## 5. Statistical procedure

Fixed here; the MDE procedure is in `mde_protocol.md`.

| Step | Method |
|---|---|
| Point estimate | Difference of means, paired by `comparison_group_id` |
| Interval | Paired bootstrap, 95%, 10,000 resamples, resampling **queries** |
| Test | Paired permutation test; exact where the discrete outcome distribution makes it cheap |
| Multiplicity | Holm correction over the pre-registered set of 12 |
| Non-inferiority (H2′ B9 half) | One-sided test against a pre-declared margin, not against zero |

**The experimental unit is the query, not the evidence document** (SPEC §10). A
query with 6 gold documents contributes one observation, not six. Records that
fail to share a `comparison_group_id` across conditions are reported as unpaired
and excluded from paired analysis, with the count shown.

---

## 6. Reporting checklist

The pilot report is incomplete without all of these. This list is the checklist
Gate 5 is evaluated against.

- [ ] Primary endpoint named, with the Week 2 calibration result that selected it
- [ ] Per-query coverage distribution, not only the mean
- [ ] 2×2 table per benchmark, with cell counts
- [ ] Difference against **B7, B9 and B10** — all three, per SPEC §7.1.3
- [ ] Pre-registered MDE next to each observed difference
- [ ] Judge agreement rate for any LLM-judged metric
- [ ] Comparison count, and confirmation it still equals 12
- [ ] Records excluded as invalid, with the reason and count
- [ ] Stratified results labelled test-grade or descriptive
- [ ] Statement of what was not measured (see §7)

## 7. What this protocol cannot tell you

Recorded so that the report's limits are written by the protocol rather than by a
reviewer:

- **Whether the gap detector fires correctly.** It can measure that gaps were
  opened and closed, not whether the right ones were. That needs the manual
  failure analysis of SPEC §11 Week 5, task 6.
- **Whether stopping was correct.** `stop.reason` records why retrieval stopped,
  not whether it should have. `docs/architecture/open_questions.md` Q-08.
- **Whether the state is used as designed.** A condition could pass the 2×2 test
  with a state that is written but never read. Detecting that requires
  instrumentation beyond the record schema — an ablation (No-State) is the
  closest available proxy, and it is a blunt one.
- **Anything about generalization.** H4 is not tested in Phase 1.
