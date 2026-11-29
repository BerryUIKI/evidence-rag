# ADR-010 — Repeats permitted; aggregation rule added; INV-13 amended

**Status:** Accepted
**Date:** 2026-11-30
**Decides:** A-10
**Amends:** `docs/architecture/invariants.md` INV-13

## Context

The register's criterion 3 was:

> *Does the analysis handle repeated runs per query, or assume one record per
> (query, condition)? The schema currently assumes the latter — `comparison_group_id`
> is not a uniqueness constraint, but the paired analysis in `evaluation_protocol.md`
> §5 assumes one observation per query per condition.*

And INV-13 in `invariants.md` said flatly: *one record per (query, condition)*.

The cost model in `review.md` changes the calculus. Three repeats on the three
agent conditions (B9, B10, B11) costs **$2,171** rather than $724 — affordable.
Meanwhile agent conditions are the ones whose action selection is non-deterministic
even at a fixed configuration, because it is an LLM call.

## Decision

**Repeats are permitted and adopted for agent conditions. An aggregation rule is
added. INV-13 is amended.**

### Why repeats

A single observation of a non-deterministic condition is a sample of size one.
The paired analysis of `evaluation_protocol.md` §5 assumes a paired observation per
query; with one run, that observation carries the condition's own variance as
noise, and the MDE (§`mde_protocol.md`) will be computed on a variance that
understates the true one.

Three repeats per query per agent condition reduces that variance by roughly √3
without changing the paired structure.

### The aggregation rule

**Records are not averaged. The primary analysis uses the mean over repeats; the
variance across repeats is reported separately.**

```
For each (query, condition):
    repeat_metric = [m(r) for r in repeats]      # e.g. coverage per repeat
    analysis_value = mean(repeat_metric)          # what enters the paired test
    reported_variance = var(repeat_metric)        # reported per condition
```

`comparison_group_id` gains a `repeat_index` in the resume key (ADR-008) but
**not** in the join key — the pairing is still on query, and repeats are averaged
before pairing.

Three consequences that must be stated in the report:

1. **The variance across repeats is a result, not a nuisance.** A condition with
   high run-to-run variance is a condition whose behaviour is unstable, and that
   is a finding about the method, not noise to be averaged away.
2. **The MDE must be computed on the repeat-averaged variance**, which is smaller
   than the single-run variance by ~1/√n. Computing it on the wrong one makes the
   design look underpowered when it is not.
3. **Deterministic conditions get one repeat.** B1 and B3 have no LLM in the
   retrieval path; repeating them buys nothing.

### Amended INV-13

Replacing *"one record per (query, condition)"*:

> **INV-13′ — Records are unique per (query, condition, repeat), and repeats are
> aggregated before pairing.**
> ```
> unique (comparison_group_id, baseline_id, variant_id, repeat_index)
> analysis groups by (comparison_group_id, baseline_id, variant_id) after aggregation
> ```
> **On failure:** with a duplicate repeat index, the aggregation double-counts one
> run. With a missing repeat, the aggregate is over a different n and the paired
> test compares unequal sample sizes.

### Repeats do not mean "best of n"

Explicitly recorded because it is the obvious temptation: a condition reporting
its best run is not comparable to one reporting its average. The aggregation is
mean, and any other statistic requires an ADR.

## The non-inferiority margin (Q-07) gets a home

Q-07 asked what margin H2′'s "at least as high as B9" requires. The answer is a
research decision, not an architectural one — but the architecture must hold it.
It becomes a pre-registration field in `Evaluation_Protocol_v1.md`, consumed by
`mde_protocol.md`, and it does not change after the pilot runs without a
`DECISIONS.md` entry. That path is what `pre_registration` in SPEC §10.2 asks
for, made concrete.

## Consequences

**Positive.** The analysis now matches the conditions it analyses. Variance is
reported rather than hidden.

**Negative.** Cost triples for agent conditions. Accepted at $2,171.

**Negative.** A subtle failure mode: if repeats are averaged *and* the variance
ignored, the report will look more precise than it is. The reporting requirement
above exists precisely to prevent that.

**Foreclosed.** A single-run pilot for agent conditions. Given the non-determinism,
one run per query per agent condition would produce a number that cannot be
distinguished from luck — and SPEC §11 Week 5's warning ("do not interpret a small
pilot as definitive evidence") would be doing more work than the design deserves.
