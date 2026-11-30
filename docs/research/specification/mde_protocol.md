# MDE protocol

Executable form of SPEC §10.1. Produces `MDE_Analysis.md` in Week 3, before any
experiment is run.

**Why this exists ahead of everything else.** With 12 comparisons and Holm
correction, the minimum detectable effect is substantially larger than an
uncorrected one. If the MDE exceeds the effect ESAR could plausibly produce, the
experiment cannot test its own hypothesis — and under v1.0 of the spec that would
have been discovered in Week 6. Finding it in Week 3 costs half a day; finding it
in Week 6 costs a week and invalidates the pilot design.

---

## Inputs

| Input | Source | Availability |
|---|---|---|
| Comparison count | `hypotheses.md` §"Comparison count" — fixed at **12** | Now |
| Variance of paired per-query differences | Week 2 calibration run, per benchmark, per endpoint candidate | Week 2 |
| Endpoint | `endpoint_decision_gate.md` — selected in Week 2 | Week 2 |
| Effective sample size | Week 2 calibration, discrete distribution | Week 2 |
| Correction | Holm over the 12 | Now |

**The calibration variance must be the paired difference variance, not the
variance of a single condition's scores.** Paired variance is usually much
smaller, and using unpaired variance inflates the MDE and can lead to a false
"design does not work" conclusion — which is the expensive direction of this
mistake.

---

## Procedure

### Step 1 — Fix the comparison count

Twelve, from `hypotheses.md`. Record it. It does not change afterwards without a
DECISIONS entry, and a change invalidates this analysis.

### Step 2 — Estimate paired variance

For each benchmark and each candidate endpoint, from the Week 2 calibration:

- Run B1 and B3 on the frozen 150-query calibration subset at the K values in
  SPEC §11 Task 7.
- Compute the paired per-query difference **B3 − B1** on the endpoint.
- Record its mean and variance. The mean is the observed baseline gap; the
  variance is what the MDE calculation needs.

If calibration data is unavailable at the time this is run, use a stated prior and
**label the estimate prior-based** in the report. A prior-based MDE is legitimate;
an unlabelled one is not.

### Step 3 — Simulate

```python
# Pseudocode, deliberately not an implementation — see "Not in scope" below.
for true_effect in grid(start=0, stop=mde_upper_bound, step=step):
    for trial in range(n_trials):
        effects = true_effect + noise(variance=paired_variance, n=n_effective)
        p = paired_test(effects)
        ...record rejection...
rejection_rate(true_effect) = ...  ->  MDE = smallest true_effect
                                         with rejection_rate >= 0.80
```

Requirements on the simulation:

- **Holm correction applied**, not a bare test.
- **`n_effective`, not `n`.** The calibration's discrete distribution gives the
  effective size; for a 2.9-gold-document benchmark it is well below the nominal
  query count and the MDE scales accordingly.
- **`n_trials ≥ 10,000`.** Fewer makes the 80%-power crossing unstable.
- **Run per benchmark separately.** The MDEs are not pooled.

### Step 4 — Report

| Field | Value |
|---|---|
| MDE per benchmark, per endpoint, in the endpoint's native units | |
| The paired variance used, and whether it was measured or prior-based | |
| Effective sample size and how it was derived | |
| Comparison count and correction | 12, Holm |
| Power and alpha | 0.80, 0.05 |

### Step 5 — The decision this enables

This is the step the whole protocol exists for:

| Situation | Action |
|---|---|
| MDE ≤ the effect size ESAR could plausibly produce | Proceed; the design can detect the hypothesis |
| MDE > plausible effect size | **Change the design before running anything** |

The levers, in order of preference:

1. **Reduce the comparison count.** Usually the right answer and always the
   cheapest — it is why the ablation table is tiered to Tier 1 only (SPEC §8).
2. **Change the endpoint.** The Week 2 gate already exists for this; a coverage
   endpoint at the ceiling has both no headroom and no power.
3. **Increase N.** Expensive, sometimes impossible on a fixed benchmark, and it
   does not help if the benchmark's discrete outcome distribution caps the
   effective size.

**If none of the three works, the Phase 1 gate fails on feasibility**, and that
is a legitimate finding: SPEC §16 asks whether there is a credible experimental
path, not whether the path exists.

---

## What "plausible effect size" means

The one number this protocol needs and cannot derive. Two ways to set it, both
acceptable if stated in advance:

- **Prior from the literature**: the largest reported gain of an adaptive
  retrieval method over an unstructured agent baseline on a comparable benchmark.
  Getting this requires the literature review, which is why the MDE runs in Week 3
  and not Week 2.
- **Judgement, stated as such**: "we consider a gain below 2 points on this
  endpoint not worth reporting". Crude, but explicit, and it converts an
  indefinite argument into a testable one.

The unacceptable version is choosing the plausible effect size after seeing the
MDE, which guarantees a design that passes.

---

## Interaction with Gate 5

SPEC Gate 5 item 5 requires the MDE next to every observed difference. The
purpose: a null result with an MDE of 0.5 points means "no effect"; a null result
with an MDE of 6 points means "no power". Those are different findings and the
report must not use the same language for both.

---

## Implementation status

**Implemented:** `experiments/calibration/mde_analysis.py`, run 2026-12-01.
Result in `datasets/audit/reports/mde_analysis.json` and
`datasets/audit/reports/MDE_Analysis.md`; decision in D-024.

Two points where the implementation differs from the pseudocode above, both
deliberate:

**It uses the paired variance, not two independent standard deviations.** The
calibration measured both conditions on the same queries, so their errors are
correlated. Using the unpaired variance would overstate the noise and inflate the
MDE — the expensive direction of that mistake, because it can produce a false
"the design is underpowered" conclusion. The script reports both so the gap is
visible rather than asserted.

**It also measures the MDE at several comparison counts.** `mde_protocol.md` names
"reduce the count" as the preferred lever; the script prices that lever at 3, 6,
12 and 21 comparisons instead of leaving it as advice.

The treatment of queries with undefined coverage (no gold annotation) is handled
upstream: the calibration drops them before pairing, and records the count.
