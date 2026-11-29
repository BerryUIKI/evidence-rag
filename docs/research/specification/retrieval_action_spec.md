# retrieval_action_spec

Defines the action space of SPEC §3.1.D. This is the `Retrieval_Action_Spec_v1.md`
deliverable of SPEC §11 Week 3, marked provisional for the same reason as the
evidence-state schema: the literature review may change what is distinguishable.

**Status:** provisional, v0.
**Revisit after:** TACER review (`notes/tacer.md`), IRCoT review (`notes/ircot.md`).

## The requirement this list has to meet

SPEC §3.1.D: "The action space and decision rules must be formally specified and
experimentally evaluated."

Two consequences. The action space must be **closed** — a policy that emits
something outside this list is an error, not a new action. And each action must
be **distinguishable in the record**, because an action whose effect cannot be
seen in `schemas/per_query_result.json` cannot be evaluated.

## The seven actions

The `action_type` values below are exactly the enum in
`schemas/per_query_result.json` `retrieval.events[].action_type` and in
`evidence_state_schema_v0.json` `retrieval_history[].action_type`. They are not
repeated in prose with different spellings anywhere in this repository.

**They are not all in `configs/schema.json` `tools.available`.** The two
non-selecting actions are absent from that enum by design: they are baseline
behaviours, not capabilities an agent can choose. A condition's config declares
what it *may do*; B3 does not "select" `single_round`, it simply retrieves once.
The five selecting actions, plus five capabilities (`search`, `dedup_blacklist`,
`scratchpad`, `structured_evidence_state`, `source_metadata`), are what the tool
list holds.

### Non-selecting

These two exist so that baselines can be expressed as conditions rather than as
separate code paths.

| `action_type` | Used by | Semantics | Parameters |
|---|---|---|---|
| `single_round` | B0–B4, B6, B7 | One retrieval of the original query, then synthesis | None |
| `fixed_round` | B7 | Retrieval of a predetermined query, repeated a fixed number of times | `round` |

`fixed_round` re-issuing the same query is what makes B7 weak: it will retrieve
the same documents and waste calls. That is deliberate — SPEC §7 calls B7 an
intentionally weak control.

### Selecting

These five are the policy's action space. Each has a precondition that the
evidence state can evaluate, which is the point: an action no state could
justify is not an action a state-driven policy can take.

| `action_type` | Precondition the state can evaluate | Parameters | Gap types it addresses |
|---|---|---|---|
| `retrieve_subquestion` | At least one `subquestions[]` with `status: open` | `subquestion_id`, `query` | `unsupported_subquestion`, `insufficient_evidence` |
| `rewrite_query` | The previous retrieval for the target returned evidence below requirement | `based_on_step`, `query` | `insufficient_evidence` |
| `broaden_scope` | The evidence for a subquestion is narrow relative to the requirement | `query`, `scope_widening` | `insufficient_evidence` |
| `independent_source` | `source_coverage` shows all evidence for a claim from one source | `claim_id`, `query` | `source_diversity` |
| `investigate_contradiction` | At least one `contradictions[]` with `status: open` | `contradiction_id`, `query` | `contradiction` |

**`unresolved_uncertainty` on its own does not select an action.** It is a
state of the claims, not a deficiency with a retrieval remedy — the agent may
report it rather than retrieve for it. Recording this is required, because an
action list that mapped every gap type to an action would imply the policy can
always act, and the case where it cannot is the interesting failure.

### Stop is not an action

`stop` appears in SPEC §3.1.D's list but is **not** an `action_type`. It is
recorded in `stop.reason` and terminates the loop. The reason is structural:
an action produces a retrieval event, and a stop does not. Putting stop in both
places means a run can record a stop with a `query_issued`, which is
meaningless.

`configs/schema.json` `tools.available` accordingly has no `stop` entry, while
`schemas/per_query_result.json` `stop.reason` has seven.

## Decision rules

SPEC §3.1.D requires them specified. **They are not specified here** — that is
the Gap Detector and Retrieval Policy design, which is a Phase 2 artefact and
which EVAL §14.3 forbids building before Gate 4.

What is specified here is the *interface* the decision rule must satisfy:

```
choose_action(evidence_state) -> action
    where action.action_type  ∈ ACTION_TYPES
      and action.parameters   satisfies the precondition of that type
      and the resulting call is within remaining_budget
```

Any decision rule satisfying that interface is implementable. The choice among
them is the contribution and is deliberately left open.

## Relationship to the config's tool list

`configs/schema.json` `tools.available` holds the **five selecting actions** plus
five capabilities that are not actions:

| Tool flag | Kind | Who has it |
|---|---|---|
| `search` | Capability: the base retrieval | All |
| `retrieve_subquestion`, `rewrite_query`, `broaden_scope`, `independent_source`, `investigate_contradiction` | Actions | See below |
| `scratchpad` | Capability: free-text working memory | B9, B10, B11 |
| `structured_evidence_state` | Capability: the structured state | B11 only |
| `dedup_blacklist` | Capability: set of seen docids | B10 |
| `source_metadata` | Capability: access to source fields | All |

`single_round` and `fixed_round` are **not** in the tool list. They are baseline
behaviours rather than capabilities: a single-round baseline does not choose to
retrieve once, it is defined by retrieving once. Putting them in a tool list
would imply an agent could select them, which contradicts the action space.

**The distinction matters for fairness.** `tools.available` is compared pairwise
across a comparison family (`configs/README.md`), and only the three capability
flags (`scratchpad`, `structured_evidence_state`, `dedup_blacklist`) are tolerated
as differences. If a retrieval action is present in one condition but not
another, `configs/validate.py` reports it as unfair — which is correct, because
SPEC §7.1.1 requires the same tools on both sides of the decisive comparison.

That check caught a real error twice. First, B9 had a narrower action set than
ESAR, which would have made the comparison measure tool access as well as
structure. Later, `retrieve_subquestion` — the action gap-driven selection most
obviously needs — was missing from every agent config. See DECISIONS D-005.

## Provisional status

The list is provisional for three reasons, each with a defined trigger:

| Concern | Trigger to revisit |
|---|---|
| Whether `rewrite_query` and `broaden_scope` are genuinely distinct actions, or one action with a parameter | IRCoT review — its next-query mechanism may make the distinction concrete or collapse it |
| Whether `independent_source` should be an action or a constraint on `retrieve_subquestion` | TACER review — if its coverage signal already handles diversity implicitly, the separate action is over-specified |
| Whether the action list is too large to learn or evaluate in a six-week phase | Tier-1 ablation results, which measure only No-State and No-Gap |

No action is added without adding it to both enums, and no enum changes without a
`schema_version` bump per `schemas/README.md`.
