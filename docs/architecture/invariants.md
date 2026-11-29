# Invariants

Properties that must hold at runtime. Each is written to be directly
implementable as an assertion or a test — which is the only reason this file
exists separately from `constraints.md`.

**The distinction:** `constraints.md` says what must be true of the *design*.
This file says what must be true of every *run*, and therefore what can be
checked mechanically.

---

## Format

Each invariant states: the property, the check, and what failing it means.

| Column | Meaning |
|---|---|
| **Check** | The condition an assertion evaluates |
| **Scope** | Per record, per condition, per family, or global |
| **On failure** | Whether the run is invalid, the record is suspect, or the system has a bug |

---

## Budget

### INV-01 — No record exceeds its declared caps

```
record.budget.retrieval_calls_used <= record.budget.retrieval_calls_cap
record.budget.input_tokens + record.budget.output_tokens <= record.budget.token_cap
```

**Scope:** per record.
**On failure:** `budget.budget_exceeded` must be `true`. If it is not, this is a
record-integrity bug, not a budget overrun — the overrun happened and went
unreported.
**Source:** C-1, SPEC §7.1.

### INV-02 — Caps are equal across a comparison family

```
for all c1, c2 in family: c1.budget == c2.budget
```

**Scope:** per family.
**On failure:** the comparison is invalid.
**Note:** already checked structurally by `configs/validate.py` before a run. It
must be re-checked on the records, because a config can be honoured incorrectly.

### INV-03 — `retrieval_calls_used` equals the number of retrieval events

```
record.budget.retrieval_calls_used == len(record.retrieval.events)
```

**Scope:** per record.
**On failure:** either the counter or the event log is wrong, and both are
load-bearing.
**Source:** `schemas/per_query_result.json`.

---

## Retrieval

### INV-04 — `final_docids` has no duplicates

```
len(final_docids) == len(set(final_docids))
```

**Scope:** per record.
**On failure:** the coverage metric is computed over a set with repeats, which
silently inflates or deflates it depending on the intersection implementation.

### INV-05 — `events` *may* contain duplicates, and that is not a failure

```
duplicates in events[].returned_docids are expected
```

**Scope:** per record.
**On failure:** this is not a check but a non-check, recorded because a
well-intentioned schema validator might "fix" it. Deduplicating events destroys
the duplicate-retrieval metric (`evaluation_protocol.md` §2.4) and makes B10
unmeasurable.
**Sources:** `schemas/README.md`, SPEC §9.2.

### INV-06 — Every `final_docid` came from some event

```
set(final_docids) subset of union(events[].returned_docids)
```

**Scope:** per record.
**On failure:** evidence appeared from nowhere. This is the check that catches a
condition that hallucinated a citation or read the corpus directly.

### INV-07 — Docids share one namespace per record

```
all docids in a record belong to record.retrieval.docid_namespace
```

**Scope:** per record.
**On failure:** cross-corpus contamination. Docids from different corpora are not
comparable and joining them silently produces wrong coverage.
**Source:** `schemas/per_query_result.json` `docid_namespace` description.

---

## Coverage and correctness

### INV-08 — Coverage is never stored

```
no field named coverage / gold_recall / recall in a record
```

**Scope:** per record.
**On failure:** a derived value has been cached, creating a second source of truth
that will drift when the metric definition changes. The endpoint changes in
Week 2, so this is not hypothetical.
**Source:** `schemas/README.md`, `evaluation_protocol.md` §2.

### INV-09 — Correctness is independent of coverage

```
judgement.correct was not computed from evidence.gold_docids
```

**Scope:** per record.
**On failure:** the 2×2 measures nothing, because its two axes are the same
variable.
**How to check:** it is not directly checkable from data. The check is structural
— the judgement path must not receive gold docids — and belongs in a code
review or a dependency assertion in A-07.
**Source:** C-3, SPEC §9.6.

### INV-10 — Gold docids come from the benchmark, not from the run

```
record.evidence.gold_annotation_source in {benchmark_original, derived, manual_audit}
```

**Scope:** per record.
**On failure:** if `gold_annotation_source` is missing or absent-valued, the gold
set's provenance is unknown and every downstream number is uninterpretable.
**Note:** `derived` and `manual_audit` are permitted and weaker. The check is that
the provenance is *stated*, not that it is `benchmark_original`.

### INV-11 — A record with no gold is excluded, not scored zero

```
evidence.gold_available == false  =>  excluded from coverage aggregates
```

**Scope:** per analysis.
**On failure:** a benchmark with partial annotations gets a coverage score
dragged toward zero by records that never had a gold set.
**Source:** `schemas/per_query_result.json` `gold_available` description;
`evaluation_protocol.md` §2.1.

---

## Pairing

### INV-12 — Paired analyses only use records with a shared group

```
paired(A, B) requires comparison_group_id values present in both A and B
```

**Scope:** per analysis.
**On failure:** an unpaired comparison is reported as paired. The count of
unpaired records must be reported, not silently dropped.
**Source:** `schemas/per_query_result.json` `comparison_group_id` description.

### INV-13′ — Records are unique per (query, condition, repeat); repeats are aggregated before pairing

*Amended 2026-11-30 by [ADR-010](adr/010-determinism.md). The previous form
required one record per (query, condition) and was not satisfiable once agent
conditions adopted repeats.*

```
unique (comparison_group_id, baseline_id, variant_id, repeat_index)
analysis groups by (comparison_group_id, baseline_id, variant_id) after aggregating repeats
```

**Scope:** global.
**On failure:** a duplicate repeat index makes the aggregation double-count one
run; a missing repeat makes the aggregate cover a different n and the paired test
compares unequal sample sizes.

**Aggregation rule** (from ADR-010):

```
analysis_value = mean over repeats      # this enters the paired test
reported        = variance across repeats   # reported per condition, never averaged away
```

Repeats apply to agent conditions (B9, B10, B11). Deterministic conditions (B1, B2,
B3) get `repeat_index: 0` only.
**Source:** `decision_register.md` A-10 criterion 3; ADR-010.

---

## Conditions and fairness

### INV-14 — A condition only uses tools its config declares

```
tool used at runtime subset of config.tools.available
```

**Scope:** per condition.
**On failure:** a condition has capability the others do not, and the comparison
measures the capability rather than the intervention.
**Note:** the config-level check exists (`configs/validate.py`); this is the
runtime check that the config was honoured.

### INV-15 — B9 cannot read structured state fields

```
B9's memory implementation exposes no gap, subquestion, or coverage accessor
```

**Scope:** per condition.
**On failure:** B9 has the capability with an empty implementation, and C-4's
boundary is nominal rather than structural.
**Source:** `decision_register.md` A-05, criterion 4.

### INV-16 — No-State is derived, not duplicated

```
No-State variant and B9 share the same memory implementation
```

**Scope:** global.
**On failure:** C-4 and C-5 are both failed, and the ablation measures
implementation drift.
**Source:** C-4, C-5, SPEC §8.

---

## Records

### INV-17 — Every record validates against the schema

```
validate(record, schemas/per_query_result.json) passes
```

**Scope:** per record.
**On failure:** the record is unusable, and a run that produced it is not a run.
**Note:** `schemas/validate.py` already implements this. It must be on the write
path, not run afterwards — a failing record discovered after a 9,000-pair run
costs the run.

### INV-18 — Failed runs are preserved

```
a failed (query, condition) produces a record with stop.reason == "error"
```

**Scope:** per record.
**On failure:** the failure leaves no trace, and the analysis treats a missing
record as a missing query rather than a failed one.
**Source:** C-10, SPEC §14.5.

### INV-19 — `schema_version` matches the schema the record was written under

```
record.schema_version == the const in the schema file in force at write time
```

**Scope:** per record.
**On failure:** records written under different schemas are silently
reinterpreted. This is the check that makes the version bump in
`schemas/README.md` meaningful.
**Source:** `schemas/README.md`.

---

## Analysis

### INV-20 — No cross-benchmark aggregate

```
no reported metric is computed over more than one benchmark
```

**Scope:** per report.
**On failure:** a difference between environments is concealed in an average.
**Source:** C-6, SPEC §4.3.
**How to check:** structurally — the results layout keys on benchmark and no
aggregation utility exists. This one is best prevented rather than detected.

### INV-21 — A reported difference carries its MDE

```
for each reported hypothesis test: mde is present and non-null
```

**Scope:** per report.
**On failure:** a null result cannot be distinguished from an underpowered design.
**Source:** C-6, SPEC Gate 5 item 5.

---

## Invariants that are conspicuously absent

Recorded so the gaps are known:

| Property | Why it cannot be an invariant |
|---|---|
| **The evidence state is used** | The No-State ablation is the only proxy. A condition could write a state and never read it, and no runtime check distinguishes that from a state that guides decisions |
| **Gaps are detected correctly** | The schema checks that a gap names a record. Whether the record justified the gap is a judgement |
| **Stopping is correct** | Q-08 |
| **The agent's self-assessment is accurate** | Q-01 — the whole point is that it is not verifiable from inside |
| **The run is reproducible** | A-10 — recording the seed does not make the model deterministic |

These five are the substantive limits of what machinery can tell you about this
system, and the pilot report should state them rather than let a reader assume
that "all invariants held" means the method worked.
