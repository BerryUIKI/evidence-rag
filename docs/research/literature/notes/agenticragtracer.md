# agenticragtracer — "AgenticRAGTracer: A Hop-Aware Benchmark for Diagnosing Multi-Step Retrieval Reasoning in Agentic RAG"

**Registry entry:** docs/research/literature/paper_registry.yaml (`id: agenticragtracer`)
**Access:** open (ACL Anthology)
**Read:** abstract only, 2026-11-30
**Reviewer confidence:** medium on the finding, low on the diagnostic method

## 1. What it does `[abstract]`

A hop-aware benchmark for diagnosing multi-step retrieval reasoning in agentic
RAG, built mainly by LLMs, supporting validation at each reasoning stage. Its
stated motivation is that prior benchmarks lack intermediate questions and are
largely manually constructed.

**Scale** `[abstract]`: 1,305 data points across several domains, stated not to
overlap with major existing benchmarks.

**Headline finding** `[abstract]`: GPT-5 reaches only **22.6% exact match on
the hardest subset**. Failures are concentrated in chains that **stop too early
or extend too far**, revealing poor step allocation relative to the task's
logical structure.

## 2. Mechanism

As a benchmark rather than a method, its relevant mechanism is the diagnostic:

- **Evidence representation** `[abstract]`: hop-level structure with
  intermediate questions, permitting validation at each reasoning stage.
- **Retrieval decisions** `[abstract]`: not proposed by the paper; measured.
- **Stopping** `[abstract]`: measured as the dominant failure mode.
- **Budget** `[abstract]`: step allocation is the thing being diagnosed.

## 3. Intersection with ESAR

The intersection is not methodological, it is motivational — and it is the
strongest empirical support the project has for ESAR's premise.

SPEC §2.2 lists six failure modes for conventional RAG. AgenticRAGTracer's
reported finding independently corroborates two of them at scale:

| SPEC §2.2 failure mode | AgenticRAGTracer finding |
|---|---|
| Premature conclusions based on incomplete evidence | "chains that stop too early" |
| Unnecessary retrieval after sufficient evidence | "chains that extend too far" |

That is what a Gap Detector (§3.1.C) and a Stopping Policy (§3.1.E) are aimed
at. The 22.6% figure is a better argument for those two components than any
reasoning the project could construct on its own.

**Consequence for the spec:** SPEC §5.4 confines this paper to "process
diagnostic". Its finding belongs in §2.2 (motivation) first, which SPEC §5.4
does state — "direct empirical support for the failure modes listed in §2.2".
The literature review should keep it in both places rather than filing it only
as a benchmark.

## 4. Difference from ESAR

Not a comparison target: AgenticRAGTracer proposes no retrieval method, so
there is no mechanism to differ from. It is a measurement instrument.

One thing to be careful about in the review: it must not be treated as the
sole performance benchmark (SPEC §5.4). Its value to this project is
diagnostic, and its LLM-constructed nature is a limitation the paper itself
acknowledges.

## 5. What is reusable

To be filled after reading the body. Candidates:

- The hop-level diagnostic rubric — could be adapted to label whether ESAR's
  stopping decision was correct at each step, which nothing in the current
  evaluation protocol measures.
- Their error taxonomy for "stop too early" vs "extend too far" — ESAR's
  `stop.reason` enum in `schemas/per_query_result.json` has six values but no
  notion of whether the stop was *correct*, only why it happened.

## 6. What is not answered

- How is "hardest subset" defined, and is the 22.6% comparable across models?
- Is the hop structure available at inference time, or evaluation-only?
- Can the diagnostic be applied to systems it was not built from?

## 7. Unverified

- That the benchmark's hop labels are reliable enough to use as a diagnostic
  instrument. It is described as LLM-built; the paper's validation of that
  construction has not been checked.

## 8. Effect on this project

- `literature_review.md` — motivation argument.
- `docs/research/specification/evaluation_protocol.md` — possible source for a
  stop-correctness metric, if §5's diagnostic rubric is adaptable.
- `schemas/per_query_result.json` `stop` object — currently records *why*
  retrieval stopped, not whether stopping was right. Closing that gap would be
  a schema change, so it needs a DECISIONS entry if pursued.
