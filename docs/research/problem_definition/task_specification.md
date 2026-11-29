# Task specification

**Purpose.** Define the retrieval task precisely enough that two implementations
would agree on what a correct run is. This is the `task_specification.md`
deliverable of SPEC §15 Task 3 and the input to the Week 3 documents in
`docs/research/specification/`.

## Definition

**Task.** Given a research question and a fixed, indexed document corpus, produce
an answer, with citations, using at most a fixed retrieval budget.

The task is *closed-corpus*: every gold document is guaranteed to be in the
corpus, and nothing outside it may be cited. This is a deliberate restriction —
open-web search is deferred (SPEC §4.2) — and it means no result from this
project may be described as evidence about open-web retrieval.

## Input

| Element | Constraint | Source |
|---|---|---|
| Question text | One question, natural language, no hop count given to the system | SPEC §5.1, §5.2 |
| Corpus | Fixed and versioned; identical across every compared condition | SPEC §7.1, `configs/schema.json` `corpus` |
| Retrieval budget | Capped; identical across every compared condition | SPEC §7.1 |
| Tool set | Declared per condition; identical except for the intervention | `configs/README.md` |

**What the system may not see:** the gold docids, the hop count, the answer, or
any benchmark metadata beyond the question text. A condition that reads any of
these is invalid and its records must be discarded rather than corrected.

## Output

A run produces one `schemas/per_query_result.json` record per
(question, condition). The substantive output is three things:

1. **Answer text** — the response, stored verbatim.
2. **Citations** — the docids the condition relies on.
3. **Uncertainty and conflict** — per SPEC §3.1.F: claims traceable to sources,
   conflicting evidence not silently discarded, remaining uncertainty explicitly
   reported.

Point 3 is a requirement on the *answer*, not a reporting nicety downstream of
it. A condition that resolves a documented contradiction by silently picking a
side has failed the task even if the answer is correct.

## Success criteria

Success is not a single number. SPEC §9.5 and §9.6 require three separable
things, and the task specification inherits that:

| Criterion | Measured by | Where defined |
|---|---|---|
| Evidence coverage | Endpoint selected by the Week 2 calibration gate | `evaluation_protocol.md`, `endpoint_decision_gate.md` |
| Answer correctness | Judge, with `judge_type` recorded | SPEC §9.3, §9.6 |
| Efficiency | Retrieval calls, tokens, latency, cost | SPEC §9.4 |

Coverage and correctness are never combined into a single score. SPEC §9.6
defines the 2×2 that keeps them separate, and the reason is that a combined
score cannot distinguish a retrieval improvement from a reasoning improvement —
which is the entire question this project asks.

## What counts as failure

| Kind | Definition | Handling |
|---|---|---|
| **Invalid run** | Exceeded budget; read gold; config did not validate | Record discarded, not repaired. Excluded from analysis with a stated count. |
| **Correct but unsupported** | Answer matches gold, but its citations do not include the gold evidence | Counted in the bottom-left cell of §9.6. **Not** a success — this is the guessing signature. |
| **Retrieved but not used** | Gold evidence in `final_docids`, absent from `answer.citations` | The top-right cell of §9.6: retrieval succeeded, reasoning failed. This is the cell ESAR is supposed to move. |
| **Budget exhausted at low coverage** | Stopped by cap, not by sufficiency | Not a failure of the condition but a diagnostic; `stop.reason` distinguishes it |

## Budget semantics

Precise definitions here because ambiguity makes §7.1's equivalence claim
unenforceable (see `docs/architecture/open_questions.md` Q-05).

- **One retrieval call** = one query issued to the retriever, returning documents.
- **Reranking is not a retrieval call.** It operates on already-retrieved
  documents. It does consume budget in the sense that its output is limited.
- **The budget cap is on retrieval calls and input tokens**, both recorded in
  `schemas/per_query_result.json` under `budget`.
- **A call that returns zero documents still counts.** It cost a call.
- **A call re-issuing an earlier query still counts.** Duplicate-retrieval rate
  (SPEC §9.2) depends on it counting, and a condition that cannot waste calls
  cannot be measured on waste.

## Out of scope

- Open-web retrieval (SPEC §4.2).
- Multi-turn dialogue.
- Report-length output (DeepResearch Bench; see `notes/deepresearch_bench.md`).
- The local-knowledge-base environment (SPEC §4.1) — see
  `docs/architecture/decision_register.md` A-09.
- Any behaviour whose success criterion is a product metric. SPEC §14.2.

## Relationship to the evidence-state documents

This file defines the task. It deliberately says nothing about how a condition
represents its knowledge while performing it — that is
`docs/research/specification/evidence_state_semantics.md`, and the separation is
intentional: B1–B9 complete this task without any structured state, which is
what makes the comparison meaningful.
