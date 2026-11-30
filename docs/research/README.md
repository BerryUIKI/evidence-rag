# Research planning index

Maps every deliverable the specification names to the file that satisfies it, or
states that it is not yet produced and why.

**Why this file exists.** SPEC §11 names its deliverables in a form
(`Literature_Review_v1.md`, `Paper_Reading_Notes/`) that does not match the
paths used here. Without an index, "is Week 1 done?" is answered by memory.

**Status legend:** `done` · `partial` · `deferred` (with reason) · `not started`

---

## Week 1 — Literature

| SPEC name | Path | Status |
|---|---|---|
| `Literature_Review_v1.md` | [literature/literature_review.md](literature/literature_review.md) | `done` (v2) — rewritten 2026-11-30 after the four full reads; includes a section checking v1's own predictions against what the papers turned out to say |
| `Research_Gap_Matrix.md` | [literature/research_gap_matrix.md](literature/research_gap_matrix.md) | `partial` — **4 of 6 neighbour rows filled in full** (TACER, IRCoT, Self-RAG, GraphRAG); RAPTOR `unread`, SC-RAG `unknown` by decision |
| `Paper_Reading_Notes/` | [literature/notes/](literature/notes/) | `partial` — 8 notes; **TACER, IRCoT, Self-RAG and GraphRAG read in full** (2026-11-30), AgenticRAGTracer and BrowseComp-Plus from abstract; 1 closed-access (SC-RAG); 1 skeleton (RAPTOR) |
| — | [literature/paper_registry.yaml](literature/paper_registry.yaml) | `done` — 9 entries with access and review status |
| — | [literature/paper_review_template.md](literature/paper_review_template.md) | `done` |
| — | [literature/gate1_evidence.md](literature/gate1_evidence.md) | `done` — the four Gate 1 criteria mapped to where each is satisfied |

**TACER, IRCoT, Self-RAG and GraphRAG are done** (2026-11-30) — every work SPEC
§6.1 names as decisive for the boundary. The literature half of Gate 1 is ready
for review: see [literature/gate1_evidence.md](literature/gate1_evidence.md).

Four rows filled, and together they show the contribution's shape: **no neighbour
both accumulates task state across rounds and stops on an evidence signal.** See
`DECISIONS.md` D-012 … D-015.

Two findings changed the plan rather than the boundary: **B6 cannot be run fairly
here** and is dropped (D-014), and **the primary endpoint has a published
precedent** in IRCoT (D-013).

**What is left in Week 1:** RAPTOR only — lowest priority, a local retrieval
comparison with no Phase 1 consumer. It cannot change the boundary.

## Week 2 — Dataset audit

| SPEC name | Path | Status |
|---|---|---|
| `Dataset_Audit_v1.md` | — | `not started` — requires dataset access |
| `Dataset_Audit.csv` | [datasets/audit_checklist.csv](datasets/audit_checklist.csv) | `partial` — 56 checks defined, all `not_run` |
| `Dataset_Integrity_Report.md` | — | `not started` — generated from checks |
| `Endpoint_Calibration.md` | — | `not started` — requires a running index |
| — | [datasets/audit_plan.md](datasets/audit_plan.md) | `done` — checks ordered by cost ÷ cost-of-late-discovery |
| — | [datasets/license_matrix.md](datasets/license_matrix.md) | `partial` — HotpotQA licence known, share-alike scope open; 4 of 6 unverified |
| — | [datasets/gate2_evidence.md](datasets/gate2_evidence.md) | `done` |

**What is actually left in Week 2:** everything that touches data. The plan is
complete; no check has been run.

## Week 3 — Research task specification

| SPEC name | Path | Status |
|---|---|---|
| `Research_Task_Spec_v1.md` | [problem_definition/task_specification.md](problem_definition/task_specification.md) | `done` |
| `Evidence_State_Schema_v1.json` | [specification/evidence_state_schema_v0.json](specification/evidence_state_schema_v0.json) | `partial` — **v0, provisional**, validated, with a worked example |
| `Retrieval_Action_Spec_v1.md` | [specification/retrieval_action_spec.md](specification/retrieval_action_spec.md) | `done` — decision rules deliberately left to Phase 2 |
| `Evaluation_Protocol_v1.md` | [specification/evaluation_protocol.md](specification/evaluation_protocol.md) | `partial` — everything except the primary endpoint, which Week 2 selects |
| `pilot_sample.json` | — | `not started` — Week 3, frozen on creation |
| `MDE_Analysis.md` | — | `not started` — Week 3, needs Week 2 variance |
| — | [specification/terminology.md](specification/terminology.md) | `done` — read first |
| — | [specification/evidence_state_semantics.md](specification/evidence_state_semantics.md) | `done` |
| — | [specification/mde_protocol.md](specification/mde_protocol.md) | `done` |
| — | [specification/pilot_sample_protocol.md](specification/pilot_sample_protocol.md) | `done` |
| — | [specification/endpoint_decision_gate.md](specification/endpoint_decision_gate.md) | `done` |

**Why the evidence state schema is v0 and not v1.** SPEC §11 Week 3 names it
`Evidence_State_Schema_v1.json`, and SPEC §14.3 forbids optimising the data model
before validation. A file called v1 that has never been tested is a v1 in name
only. It is `v0` with `x-status: provisional` in the schema itself, and it
becomes v1 after the literature review either confirms it or changes it.

## Problem definition

| Path | Status |
|---|---|
| [problem_definition/research_questions.md](problem_definition/research_questions.md) | `done` |
| [problem_definition/hypotheses.md](problem_definition/hypotheses.md) | `done` — hypothesis text verbatim from SPEC §2.3; adds proxy variables, failure conditions, and a fixed comparison count of 12 |
| [problem_definition/task_specification.md](problem_definition/task_specification.md) | `done` |

## Contribution

| Path | Status |
|---|---|
| [publication/contribution_boundary.md](publication/contribution_boundary.md) | `done` — includes the falsification table for the contribution statement |

---

## Deliverables deliberately not produced

| Deliverable | Why not |
|---|---|
| `Dataset_Audit_v1.md` | Would be fiction without dataset access |
| `Endpoint_Calibration.md` | Same — it is a measurement |
| `pilot_sample.json` | Week 3, and freezing it before the audit would freeze it on an unverified dataset |
| `MDE_Analysis.md` | Needs the Week 2 variance |

## The one thing that is not a document

Every file above can be checked for internal consistency. None of them can tell
you whether ESAR works. The reading (Week 1) and the measurements (Week 2) are
the parts that require a person and a machine, and no amount of planning
substitutes for them.

## Cross-reference integrity

Three enums must agree and are checked mechanically:

- `schemas/per_query_result.json` `retrieval.events[].action_type`
- `docs/research/specification/evidence_state_schema_v0.json` `retrieval_history[].action_type`
- `docs/research/specification/retrieval_action_spec.md`

The config tool enum in `configs/schema.json` holds the five selecting actions
plus five capabilities, and deliberately not the two non-selecting actions.

The check is in the verification section of the commit that added this file, and
it found two real inconsistencies the first time it ran.
