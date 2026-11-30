# Endpoint decision gate

Executable form of SPEC §11 Week 2 Task 7's decision table. Runs between Week 2
and Week 3, and its output is binding on everything downstream.

**The endpoint is not chosen by preference.** It falls out of the measured
headroom, because a coverage metric on a saturated baseline has no room to
demonstrate anything and no power to detect an effect that would matter.

---

## The problem this solves

BrowseComp-Plus averages **2.9 gold documents per query**. At that density
recall saturates quickly as K grows, and per-query recall takes only a handful of
discrete values — 0, 1/3, 2/3, 1 for a three-gold query.

If B3 (hybrid + reranker) already reaches high recall at the agent's typical
budget, then:

- the improvement space is small, and
- the effective sample size is well below the nominal query count, so
- the MDE may exceed any plausible effect.

All three follow from one measurement. That is what Task 7 is.

---

## Procedure (Week 2)

1. Draw a 150-query calibration subset per core benchmark, per
   `pilot_sample_protocol.md`.
2. Run **B1 (BM25)** and **B3 (Hybrid + Reranker)** at K ∈ {5, 10, 20, 50, 100}.
3. For each K, report per benchmark:
   - mean `gold_relative_coverage`
   - the **full per-query distribution**, not just the mean
   - nDCG@10
   - the fraction of queries already at coverage 1.0
4. Report the **discrete recall distribution** and the implied **effective
   sample size**.
5. Apply the gate below.

Note that this is the only place in Phase 1 where B1 and B3 are compared against
each other as a diagnostic. They are not a hypothesis test, and their difference
is not reported as a result.

## The gate

Let `r = mean gold_relative_coverage of B3 at K = 10`.

| `r` | Endpoint for Phase 1 | Rationale |
|---|---|---|
| **< 0.60** | `gold_relative_coverage` at a stated budget | Headroom exists; a coverage metric can show a difference |
| **0.60 – 0.85** | Budget-to-full-coverage: fraction of queries reaching complete gold coverage within N retrieval calls | A strong baseline is near, but not at, the ceiling. Coverage has little room; **cost-to-complete has plenty, and is what an adaptive policy should improve** |
| **> 0.85** | Efficiency (retrieval calls and tokens to reach full coverage); shift hypothesis-testing weight to MuSiQue | Coverage cannot carry the paper. MuSiQue's hop dependencies create real headroom because a missed early hop makes later evidence unreachable |

**The middle band is the interesting case and the one most likely to occur.** It
is the situation where a poorly-designed experiment finds nothing: the baseline
looks strong, the metric looks saturated, and the actual difference is in how
much work it took to get there.

## Binding consequences

Once the band is chosen:

| Consequence | Where |
|---|---|
| Primary endpoint fixed for Phase 1 | `evaluation_protocol.md` §2 |
| Comparison count confirmed at 12 | `hypotheses.md` |
| MDE computed on this endpoint's variance | `mde_protocol.md` |
| Pre-registration completed | implementation_plan §Evaluation protocol |
| Changing it later requires a DECISIONS entry stating what earlier results no longer stand | `DECISIONS.md` |

## What the gate must not be allowed to become

Three failure modes to guard against, all of which look like diligence:

1. **Choosing the band that the evidence would favour.** The measurement happens
   before the decision; the decision rule is written now; the two are not
   revisited together.
2. **Re-running the calibration until a band appears.** One draw, one
   measurement. If the result is ambiguous between bands, the report says so and
   records the choice — it does not re-sample.
3. **Picking the endpoint and then reporting against a different one "for
   context."** One primary endpoint per benchmark. Others may appear as secondary
   and must be labelled as such.

## Output

`Endpoint_Calibration.md`, containing:

- the per-K tables, per benchmark
- the discrete coverage distributions
- the effective sample size with its derivation
- the measured `r` and the selected band
- the selected endpoint, stated in the form `evaluation_protocol.md` expects
- the name of the person or process that made the call, and the date

The last item is not ceremony. In four weeks, when someone asks why the endpoint
is budget-to-full-coverage, the answer must be a measurement rather than a
recollection.

## What this gate does not decide

- **Whether the benchmark is worth using.** If both benchmarks land in the >0.85
  band, the question becomes whether *any* of Phase 1's benchmarks can support the
  hypothesis, and that is a Gate 2 problem rather than an endpoint problem.
- **The K to use at full budget.** The calibration sweeps K; the conditions run at
  whatever K their config declares. Those should agree, and the agreement is
  checked at config review rather than here.


---

## Status

**Decided 2026-12-01 (D-023): `gold_relative_coverage`, low band, on all 830
queries.** B3 recall at K=10 was 0.0703.

**The MDE analysis (D-024) then found the design as specified has an MDE of 2.17
coverage points against a 2.0 threshold — but measured on the wrong comparison.**
B3 − B1 pairs two unrelated retrievers. The experiment pairs B11 against B9 and
B10, which share retriever, reranker, corpus and model; their paired variance
should be smaller by an unmeasured factor.

The endpoint therefore stands pending measurement of the actual comparison's
variance. See `MDE_Analysis.md` and D-024. This section exists so that the gate's
status is not read from its opening paragraphs alone.
