# ADR-007 — Evaluation is a separate pass, keyed on (record, judge)

**Status:** Accepted
**Date:** 2026-11-30
**Decides:** A-07
**Satisfies:** C-3, and the judge-agreement requirement of SPEC §9.6

## Context

SPEC §9.6 requires the judge's nature to be auditable and requires agreement
rates to be reported. SPEC §9.6 also warns that 2–5% judge disagreement is fatal
against a 2-point effect. C-3 requires that correctness never be computed from
coverage.

The register's criterion 1: *does it make it easy to re-judge with a different
judge without re-running retrieval? It must.*

## Decision

**Three stages, each producing an artefact the next consumes.**

```
Stage 1  run        →  per_query records with judgement.correct = null
Stage 2  judge      →  fills judgement.* ; keyed by (record_id, judge_id)
Stage 3  analyse    →  reads judged records ; computes coverage, the 2×2, tests
```

### Stage 1 leaves correctness null

`schemas/per_query_result.json` permits `correct: null`, requiring a note to
justify it. During a run, **null is the normal state**, and the note is
`"awaiting judgement"`. This is how C-3 is structurally satisfied: the retrieval
path has no access to a correctness value because none exists yet.

A run whose records already carry `judgement.correct` is a run that judged inline,
and it fails the C-3 check.

### Stage 2 is keyed and cached, not timed

```
judge_key = sha256(record.answer.text || \x00 || judge_id || \x00 || rubric_version)
```

Re-judging with the same judge on the same answer is free. Re-judging with a
different judge costs a second pass and produces a comparable table — which is how
the agreement rate gets computed at all.

The judge is **not** the research model. It is `gpt-4.1` for BrowseComp-Plus,
matching the benchmark's own protocol (SPEC §9.1) so the numbers are comparable
to published ones. A second judge for the agreement estimate is a separate
`judge_id` and the same machinery.

### Stage 3 computes coverage

`gold_relative_coverage` is computed here, from
`evidence.gold_docids ∩ retrieval.final_docids`, and **never stored back into the
record**. INV-08 forbids storing it. The endpoint changes in Week 2, and a stored
derived value would encode the assumption the calibration exists to test.

## The cost this adds

The judgement pass was excluded from `review.md`'s cost model and should not be:
3,230 queries × 4 conditions = 12,920 judgements, plus a second judge for the
agreement sample. At GPT-4.1 rates on short answers this is a few hundred dollars
— less than the run, but not nothing, and it is the line item most likely to be
forgotten.

## Why not inline judgement

Criterion 2. Inline judgement means the judge runs during the retrieval loop, and
a judge failure kills the run. Worse, the judge would be in the same process as
the retrieval, which is exactly the arrangement that makes it easy to pass gold
docids along a convenience path — C-3's failure mode.

## Why the three-stage split is not over-engineering

Each stage is independently re-runnable:

| Change | Cost |
|---|---|
| New judge | Re-judge only (stage 2) |
| New metric | Re-analyse only (stage 3) |
| New prompt | Re-run and re-judge and re-analyse |
| Fix a bug in the 2×2 | Re-analyse only |

Without the split, every one of these costs a full re-run. With 12,920
condition-queries at $724, that difference is the difference between iterating
and not iterating.

## Consequences

**Positive.** C-3 is structural. Judge comparison is cheap. A metric definition
change costs minutes.

**Negative.** A record is schema-incomplete until judgement. Anything that reads
records must tolerate `correct: null`, and the analysis stage must refuse to treat
null as incorrect. INV-17 (every record validates) still holds — null is legal.

**Foreclosed.** A source of truth that pairs retrieval and judgement in one
object. That is the arrangement the schema was written to prevent.
