# Schemas

Machine-checkable definitions that Phase 1 depends on. Both files here exist because a requirement stated in prose was not enforceable without them.

| File | Purpose | Spec section |
|---|---|---|
| `per_query_result.json` | The record every evaluated `(query, condition)` produces | §10.3, §14.1 |
| `examples/` | Two valid records and one deliberately invalid fixture | — |
| `validate.py` | Validates records; also asserts the invalid fixture is rejected | — |

**Current schema version: `1.1.0`.** See the change history at the end.

## Why this schema exists

§10 of the specification requires paired bootstrap confidence intervals, Holm correction, hop-stratified analysis, and per-query retention. §9.6 requires a 2×2 crossing of retrieval success against answer correctness. §9.2 requires a duplicate-retrieval rate. §7.1 requires that budgets be *equivalent*.

None of those are computable after the fact unless every condition writes the same record. Without a shared shape defined before the baselines are written, each baseline invents its own log format, and Week 5's paired comparisons require re-running everything. Hence: this file is a Week 1 deliverable, and the first baseline is not written until it validates.

## Design decisions worth knowing

**Raw, not derived.** The record stores what was observed — retrieval events, docids, token counts, the answer, the judgement — and nothing computed from them. Gold recall, complete-coverage, duplicate rate, and the 2×2 cells are all derived at analysis time. There is deliberately no `gold_recall` field: a cached derived value is a second source of truth that drifts the moment a metric definition changes, and the metric definition *will* change (see the endpoint decision gate in Week 2).

**`retrieval.events` keeps repeats; `final_docids` does not.** Duplicate-retrieval rate is a headline metric under §9.2, and it is only computable if the per-round returned docids survive. `final_docids` is the distinct evidence set, which is what gold recall is measured against. Keeping both, with different semantics, is the point.

**Correctness and coverage are stored independently.** `judgement.correct` is never stored as a function of coverage, and coverage is never stored at all. The 2×2 table is built by crossing the two at analysis time. This is the structural enforcement of §9.5's "both must be measured independently" — if the record held a combined field, the independence could be quietly lost by writing a different combination.

**`judge_type` is required.** §9.6 argues that primary endpoints must be programmatic because 2–5% LLM-judge noise is fatal against a 2-point effect. Recording whether a judgement came from a program, a model, or a human makes the judge's nature auditable instead of assumed, and lets an analysis filter to programmatic judgements alone.

**`comparison_group_id` is the join key.** Records can only enter a paired comparison if they share this value — same query, same budget, same sample. A record whose group appears in only one condition is unpaired and must be reported as such, rather than silently dropped, because silent dropping is how a paired analysis becomes an unpaired one without anyone noticing.

**B8 is absent from the `baseline_id` enum.** The specification leaves B8 unassigned on purpose (§7), so that material written against v1.0 numbering cannot bind to the wrong baseline. The schema enforces the same absence.

**`extensions` is free-form on purpose.** Evidence-state size, gap counts, contradiction counts and planner decisions are still being designed and will change. Requiring a schema version bump for each one would either slow the work or produce version churn. The rule is that nothing in the core schema may move into `extensions`, and no analysis may depend on an `extensions` field without naming the schema version it was written against.

**`budget` reports used *and* cap.** A used-count without a cap cannot demonstrate budget equivalence (§7.1); a cap without a used-count cannot show the condition stayed inside it.

## Validating

```bash
python schemas/validate.py                       # validate the bundled examples
python schemas/validate.py path/to/records.json  # a single record, or a list
python schemas/validate.py path/to/records.jsonl # one record per line
```

Exit code is 0 only when every record validates *and* the invalid fixture is rejected with every declared violation present. A validator that passes everything is worse than no validator, which is why the negative check exists.

The only dependency beyond the standard library is `jsonschema`.

## Not in this directory

`configs/schema.json` (§13, §14.1) lives at [../configs/schema.json](../configs/schema.json).
It is where the eight reproducibility categories of §14.1 become required fields
of a config rather than a checklist someone is trusted to remember.

## Change history

### 1.1.0 — 2026-11-30

**Added `repeat_index` (required, integer ≥ 0).**

Origin: [ADR-010](../docs/architecture/adr/010-determinism.md). The architecture
review determined that agent conditions (B9, B10, B11) are non-deterministic even
at a fixed configuration, because action selection is an LLM call. One observation
per query would carry the condition's own variance as noise, and the MDE would be
computed on a variance that understates the true one. Repeats were adopted at
$2,171 for the full run — affordable.

**The consequence for anything reading records: records are no longer unique per
(query, condition).** The analysis must aggregate repeats before pairing:

```
analysis_value = mean over repeats
reported       = variance across repeats   (never averaged away)
```

`docs/architecture/invariants.md` INV-13 was amended to INV-13′ in the same
change. An analysis written against 1.0.0 that assumes one record per
(query, condition) is wrong under 1.1.0, and that silent breakage is what the
version field exists to make visible.

No records existed under 1.0.0, so no migration was needed. Two example records
were updated and the invalid fixture was kept accurate.

### 1.0.0 — 2026-11-30

Initial schema.
