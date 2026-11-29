# Evidence state semantics (v0, provisional)

**Status:** provisional. `evidence_state_schema_v0.json` is the executable form;
this document explains each field and, more importantly, what would cause it to
change.

**Authority:** SPEC §3.1.B lists the required contents; SPEC §3.2 gives a
conceptual starting point and says explicitly not to optimise the data model
around unvalidated assumptions. This file obeys that: every section ends with a
`Revisit after:` line naming the evidence that would justify a change.

---

## The one requirement that is not negotiable

SPEC §3.1.B: the state "must be machine-readable and operationally usable by the
retrieval policy. It must not be implemented merely as an unstructured text
summary."

That sentence constrains the schema more than its length suggests. It means:

1. **Every field must be readable by a decision rule.** A field nothing reads is
   not state, it is commentary, and it should not be in the schema.
2. **Every gap must name the record that produced it.** The `target.record` field
   enforces this. A gap that exists only as a sentence is the unstructured
   summary §3.1.B prohibits, and it cannot be counted — which makes Gap
   Resolution Rate (§9.2) uncomputable.
3. **Derived values must not be stored.** If a rule can compute it from other
   fields, storing it creates a second source of truth that drifts.

Point 3 is why v0 stores `retrieval_history[].new_docids` alongside
`returned_docids`. That looks like a violation of its own rule and is the
clearest open question in this document — see below.

---

## Field-by-field

### `subquestions[].evidence_requirement`

**Why it exists.** Without a stated requirement, "insufficient evidence" is a
judgement. With one, it is a comparison: `len(evidence supporting sq) <
min_items`. The gap detector of §3.1.C is only operational if insufficiency is
checkable rather than felt.

This is the field that most distinguishes a state from a scratchpad. B9 has the
subquestions and the evidence; it does not have the requirement recorded before
retrieval began.

**Risk.** A planner that states requirements too loosely makes every subquestion
coverable and the gap detector useless; too tightly, and nothing ever covers.
The threshold is not in the schema because it is a policy parameter, but the
schema is what makes the policy's choice visible and ablatable.

`Revisit after:` TACER review — whether a coverage signal needs per-subquestion
requirements at all, or a single global sufficiency criterion suffices. If TACER
gets comparable efficiency with one global signal, the per-subquestion structure
is over-engineered.

### `subquestions[].depends_on`

**Why it exists.** MuSiQue's questions are 2–4 hops, and the hops are ordered. A
flat subquestion list cannot represent "the third hop cannot be assessed until
the first is resolved", which is exactly the situation where `missing_relation`
is the correct diagnosis rather than `insufficient_evidence`.

Without this field, hop dependencies collapse into a flat insufficiency count,
and the gap detector cannot distinguish *we searched and found too little* from
*we never had what we needed to search for it*.

`Revisit after:` MuSiQue audit — whether the hop structure is available at
inference time or is evaluation-only. If evaluation-only, `depends_on` must be
inferred by the planner, which is a much harder problem and a different claim.

### `evidence_items[].used_in_context`

**Why it exists.** "Retrieved" and "read" are different. A condition can retrieve
a document and fail to place it in the prompt because of truncation. Aggregating
both under one flag makes the failure invisible.

`Raise to record level?` Potentially. The record schema's
`retrieval.evidence_text_used` is a single boolean, which cannot express
"retrieved 8, used 5". This is `docs/architecture/open_questions.md` Q-04.

`Revisit after:` the first implementation run, when truncation frequency is
observable rather than hypothetical.

### `supported_claims[].evidence_ids` — non-empty

**Enforced.** A claim with no evidence is not a supported claim, and the schema
rejects it rather than letting the two look alike. This is the field that makes
SPEC §3.1.F's "claims should be traceable to sources" checkable.

`Revisit after:` Self-RAG review — it may have a notion of a claim supported by
internal knowledge rather than retrieved evidence. If so, either this project
excludes that case or the enum needs a `support_kind` field.

### `unresolved_gaps[].type` — the six

**Enforced as an enum.** The six values come from SPEC §3.1.C and appear
identically in `configs/examples/b11_esar.json` `extensions.gap_signals`. If one
changes, both change, and the change is recorded.

**The mapping to traceable records is the load-bearing part:**

| Type | Must reference | Rationale |
|---|---|---|
| `unsupported_subquestion` | `subquestions[]`, status open | The subquestion is the thing lacking |
| `missing_relation` | `subquestions[]`, a `depends_on` edge | The relation is the missing thing |
| `insufficient_evidence` | `subquestions[]`, requirement unmet | Measurable against `min_items` |
| `contradiction` | `contradictions[]` | **Enforced by a cross-field rule** |
| `source_diversity` | `source_coverage` | The count is the evidence |
| `unresolved_uncertainty` | `supported_claims[]`, low confidence | The claim is the uncertain thing |

The `contradiction` row is the only one enforced structurally, because it is the
only one where a policy could plausibly report a detection it never recorded.
The others are enforced by convention and by the fact that a rule reading them
needs the referenced field.

`Revisit after:` IRCoT and GraphRAG reviews, which may expose a `missing_relation`
that is not a hop dependency, at which point the type needs splitting.

### `contradictions[]` — and what resolution means

**Resolution is not elimination.** A condition that reports both sides and
explains why they disagree has resolved the contradiction for the purposes of
SPEC §3.1.F. A condition that picks one side silently has not, and the schema
cannot detect that — it records what the condition *reports*. That gap between
reporting and behaviour is not closable from the record alone; it is why the
pilot includes manual failure analysis.

`Revisit after:` GraphRAG review, which may have a principled resolution scheme
worth adopting rather than inventing.

### `source_coverage` — the naming hazard

**This is the single most dangerous field in the schema.**

It is a **self-assessed** count over items retrieved. The evaluation endpoint is
**gold-relative** coverage. They share a name and nothing else. An
implementation that conflates them will optimise toward self-assessed coverage
while the report measures gold-relative coverage, and the mismatch will read as
a method that fails to deliver rather than a measurement error.

**Queued change for v1:** rename to `self_assessed_coverage`. It is not done in
v0 because a rename during the provisional phase churns the example files for no
analytical gain. It must be done before any implementation reads this field.

See `terminology.md`, "Coverage: two different quantities with one name", and
`docs/architecture/open_questions.md` Q-01.

`Revisit after:` the Week 2 calibration, which produces the first gold-relative
numbers and therefore the first opportunity to see the two quantities diverge.

### `retrieval_history[].new_docids` — a stored derivation

**This violates the no-derived-values rule, deliberately.**

`new_docids` is computable from `returned_docids` and the union of earlier
steps. It is stored because the marginal-value stopping rule (§3.1.E) reads it
every round, and recomputing a set difference from accumulated history is the
kind of derivation that silently drifts when the accumulation is wrong.

**The honest accounting:** it is a cache with an invariant. The invariant —
`new_docids == returned_docids \ seen_so_far` — should be checked by a validator
in the implementation, and a violation is a bug in the state update rather than a
data error. If the implementation cannot maintain that invariant cheaply, the
field should be removed and the rule should recompute.

`Revisit after:` `docs/architecture/decision_register.md` A-05, when the loop
abstraction shows whether the invariant is cheap or not.

### `retrieval_history[].addressed_gap_id`

**Why it exists.** A policy claiming to select from gaps must record which gap it
selected from. Without this field, "gap-driven" is unfalsifiable — the claim can
always be made retroactively.

This is the field that makes H2′ auditable rather than merely asserted, and it is
the concrete meaning of "gap-driven retrieval" as distinct from "adaptive
retrieval".

`Revisit after:` nothing scheduled. This field is the mechanism under test and
should survive the provisional phase intact.

### `remaining_budget` — remaining, not used

**Why remaining.** The stopping rule reads what is left. Used counts belong in
the per-query record, where they are reported. Storing both in the state would
duplicate the record's `budget` block and create the usual drift.

`Revisit after:` nothing scheduled.

---

## What v0 deliberately omits

| Omitted | Why | Consequence |
|---|---|---|
| Reasoning / chain-of-thought | ESAR's claim is a state-level construct independent of the reasoning text (SPEC §6.1, and the only distinction from SC-RAG's title). Including it would collapse the distinction the project depends on. | The state cannot represent IRCoT-style interleaving directly |
| Confidence intervals on claims | A single scalar `confidence` is enough for the uncertainty gap type; uncertainty quantification is a separate research question | Finite precision on claim reliability |
| Source reliability / authority | Not in scope for Phase 1 benchmarks, which have no authority annotations | `independent_source` action cannot weigh sources, only count them |
| Cross-query memory | The task is single-question (see `task_specification.md`) | No capacity for multi-turn |

## The question v0 does not answer

**Whether any of this is better than a scratchpad.** That is precisely what the
project is testing, and the schema is a design hypothesis — a set of fields that
*might* be operationally useful. SPEC §14.3 says not to build the full ESAR agent
before Gate 4, and this schema is deliberately at the boundary: detailed enough
to be executable, not detailed enough to imply the answer.

If the pilot shows that No-State performs as well as ESAR-full, the correct
conclusion is that the gap-detection fields were not doing work, not that the
schema was badly implemented. The schema was built to make that outcome
detectable.
