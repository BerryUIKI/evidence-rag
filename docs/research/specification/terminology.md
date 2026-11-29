# Terminology

**Read this before any other file in `docs/research/specification/`.**

Several terms in the specification are used in more than one sense, and at least
one pair of them is dangerous because the two senses are easy to conflate in
code. This file fixes a meaning per term and cites where it comes from. Where
the spec is ambiguous, the ambiguity is recorded rather than resolved silently.

Terms are ordered by how much damage a misreading causes, not alphabetically.

---

## DANGEROUS — do not conflate

### Coverage: two different quantities with one name

| Term | Definition | Visible to the agent? | Where |
|---|---|---|---|
| **Gold-relative coverage** | The fraction of `evidence.gold_docids` present in `retrieval.final_docids` | **No.** Computed after the run | SPEC §9.5, `schemas/per_query_result.json` |
| **Self-assessed coverage** | The agent's estimate of how well its evidence answers its subquestions, maintained inside the Evidence State | **Yes.** Updated every round | SPEC §3.1.B (`source_coverage`), §3.1.C |

**Why this matters.** §9.5's endpoint is gold-relative. ESAR's internal
`source_coverage` field is self-assessed. These are not the same number, not
computed from the same inputs, and not even close in general — a condition can
believe it has covered a subquestion and be wrong, which is precisely the failure
mode AgenticRAGTracer reports.

If an implementation uses one name for both, the retrieval policy will optimise
towards self-assessed coverage and the report will measure gold-relative
coverage, and **the mismatch will look like a method that fails to deliver rather
than a measurement error**.

**Required practice:** the evidence state's field is `self_assessed_coverage`.
The metric is `gold_relative_coverage`. Neither is ever abbreviated to
"coverage" in code. In prose, "coverage" without a qualifier refers to the
metric, because that is what the paper reports.

This is `docs/architecture/open_questions.md` Q-01.

### Coverage vs complete coverage

- **Coverage** is continuous: fraction of gold retrieved.
- **Complete coverage** is a boolean: all gold documents retrieved.

They behave differently because the benchmark has about 2.9 gold documents per
query. Recall can only take values like 0, 1/3, 2/3, 1, so the continuous metric
is coarse and the boolean is not much coarser. This is why the Week 2 calibration
measures the discrete distribution rather than the mean (SPEC §11 Task 7).

---

## Core terms

### Evidence state

The structured, machine-readable representation of what a condition has
established, what it has not, and what budget remains. Defined by
`evidence_state_schema_v0.json`. SPEC §3.1.B requires it be machine-readable and
*operationally usable* — "must not be implemented merely as an unstructured text
summary" — which is the requirement that separates B11 from B9.

### Gap

An identified deficiency in the evidence relative to the task. The spec
enumerates six types (SPEC §3.1.C), and `evidence_state_schema_v0.json` fixes
them as an enum:

| Type | Definition | Traceable field |
|---|---|---|
| `unsupported_subquestion` | A subquestion with no evidence satisfying its requirement | `subquestions[].status` |
| `missing_relation` | Two established facts that the task requires be connected, with no evidence connecting them | `subquestions[].evidence_requirement` |
| `insufficient_evidence` | Evidence exists for a subquestion but below its stated requirement | `subquestions[].evidence_requirement` |
| `contradiction` | Sources conflict | `contradictions[]` |
| `source_diversity` | All evidence for a claim originates from one source | `source_coverage` |
| `unresolved_uncertainty` | A claim is asserted with confidence below threshold | `supported_claims[].confidence` |

**The "traceable field" column is a hard requirement, not a convenience.** Every
gap must point at a structured record that produced it. A gap that exists only
as a sentence in a prompt is the unstructured summary §3.1.B forbids, and it
cannot be counted, resolved, or measured — so the Gap Resolution Rate of §9.2
becomes uncomputable.

### Contradiction

Two evidence items supporting incompatible claims about the same object. Not a
gap of type `contradiction` — that type is the *detection*; the contradiction
itself is the record in `contradictions[]`.

Resolution is not required. SPEC §3.1.F requires only that it not be silently
discarded. A condition may report both sides; that is the correct behaviour.

### Duplicate retrieval

A retrieved docid that appeared in an earlier retrieval event of the same run.
Counted per SPEC §9.2 as the fraction of retrieved docids that were repeats.

This metric is the reason `retrieval.events` in `schemas/per_query_result.json`
preserves repeats while `final_docids` does not. A schema that deduplicated at
write time would make the metric uncomputable.

### Retrieval action

One of the seven operations in `retrieval_action_spec.md`. The two non-selecting
ones (`single_round`, `fixed_round`) define baseline behaviour; the remaining five
are choices a policy can make. The enum in `schemas/per_query_result.json`
`retrieval.events[].action_type` and `evidence_state_schema_v0.json`
`retrieval_history[].action_type` are both derived from this list and must stay
identical to it — there is a mechanical check.

`configs/schema.json` `tools.available` holds the five selecting actions plus five
capabilities (`search`, `scratchpad`, `structured_evidence_state`,
`dedup_blacklist`, `source_metadata`), and deliberately **not** the two
non-selecting ones, which are behaviours rather than capabilities.

### Budget

Two independent caps, both recorded:

| Cap | Unit | Recorded in |
|---|---|---|
| Retrieval calls | count | `budget.retrieval_calls_cap` |
| Input tokens | tokens | `budget.token_cap` |

**Equated budget** means both caps are identical across compared conditions
(SPEC §7.1). A comparison with equal call caps and unequal token caps is not
equated, and `configs/validate.py` reports it.

### Stop

Termination of retrieval. Recorded as `stop.reason` with seven values, of which
`evidence_sufficient` and `budget_exhausted` are the two that matter for the
Stopping Policy hypothesis: they are the difference between a policy that
decided and a policy that ran out.

**Not recorded, and this is a known gap:** whether the stop was *correct*. A
condition can stop for the right stated reason and be wrong. See
`docs/architecture/open_questions.md` Q-08.

### Condition

One (baseline, variant) pair — for example B11 with `variant_id: full`, or
B11 with `variant_id: No-State`. Config is per-condition; records are
per-(query, condition).

**Baseline and condition are not synonyms.** B9 alone is not a condition; B9
with `variant_id: full` is.

### Comparison family

A set of conditions intended to be compared against each other under SPEC §7.1.
Declared in `configs/schema.json` `comparison_family`. Families are checked for
fairness; conditions outside a family produce reference points, not hypothesis
tests.

---

## Terms the spec uses loosely

Recorded so that they are not read more precisely than they are:

- **"Evidence item"** — sometimes a document, sometimes a passage. The schema
  uses docid, so at Phase 1 granularity an evidence item *is* a document.
  Chunking is an `docs/architecture/decision_register.md` A-03 question, and if
  the answer is sub-document chunks this term needs to be revisited.
- **"Sufficient evidence"** — deliberately undefined in the spec, because
  defining it is part of the contribution. `evidence_state_semantics.md` gives
  the working definition and marks it revisable.
- **"Research question"** — the user-facing question. Not to be confused with
  RQ1–RQ3 in `problem_definition/research_questions.md`, which are the
  project's own research questions. The collision is unfortunate and is noted
  here rather than resolved by renaming either.
