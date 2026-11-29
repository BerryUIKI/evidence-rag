# ADR-006 — Budget enforced in the loop, asserted in the retriever

**Status:** Accepted
**Date:** 2026-11-30
**Decides:** A-06
**Satisfies:** C-1

## Context

SPEC §7.1 requires equivalent budgets; SPEC §14.4 forbids attributing to the
method a gain caused by a larger one. The record schema has
`budget.budget_exceeded`, which implies a run **can** exceed — so the mechanism
must be able to detect and record that, not only prevent it.

The register's criterion 2 was the awkward one: does exceeding produce a *record*,
or an exception with no record? C-10 requires preserving the failed run.

## Decision

**Three layers, each doing a different job.**

```
Loop        : checks remaining budget before issuing an action; stops with
              stop.reason = "budget_exhausted" when the next action would exceed
Retriever   : asserts the call is within the cap it was given; raises on violation
Record      : budget_exceeded = (used > cap) at write time, never assumed false
```

The loop's check is the primary control. The retriever's assertion is a
backstop that catches a loop bug. The record's flag is the ground truth, computed
from observed counts rather than from what the loop believed.

## Why the backstop is not redundant

The loop decides whether to issue a call. The retriever decides how many
documents come back. A loop bug (off-by-one round, a retry) produces an
over-budget call that the loop will not notice — because the loop thinks it
already checked. The assertion catches it at the point where the cost is actually
incurred.

The assertion does not prevent the call. It raises, the run is recorded with
`stop.reason: "error"` and `budget_exceeded: true`, and the record is retained
per C-10.

## Token accounting: before or after

The register asked whether the loop knows token cost before or after the call it
is deciding on. **After — and this is a real limitation.**

Input tokens for a call cannot be known before the prompt is assembled, and the
prompt depends on the call. The loop therefore:

1. Estimates input tokens for the candidate action (`count_tokens` on the
   assembled prompt — cheap, no generation).
2. Refuses the action if estimate + output cap would exceed remaining tokens.
3. Records actual usage after the call.

The estimate can be wrong in the direction of *under*-estimating when tool results
are larger than expected. That is what `budget_exceeded` catches.

**Stated as a limitation, not smoothed over:** the token cap is enforced on an
estimate, so a condition can exceed it slightly. Those records are retained with
`budget_exceeded: true` and are excluded from budget-equated comparisons unless the
analysis says otherwise — which `schemas/per_query_result.json` already specifies.

## Reranking and token budget

Reranking is not a retrieval call (ADR-002). If the reranker is an LLM it
consumes tokens, and those tokens count against the token cap. If it is a
cross-encoder it does not, and the two conditions have different hidden costs —
recorded in `open_questions.md` Q-05's second half and left as a research
parameter rather than resolved here.

## Consequences

**Positive.** C-1 is enforced at the point of expenditure and verified from the
record. A config that claims equivalence (checked by `configs/validate.py`) is
matched by a runtime that honours it.

**Negative.** `count_tokens` is an extra API call per action. It is cheap, and it
is cached by the same mechanism as everything else (ADR-004).

**Foreclosed.** A design where the retriever owns the budget. That would put the
enforcement point inside the thing being measured, and a retrieval baseline that
manages its own budget is not a controlled comparison.
