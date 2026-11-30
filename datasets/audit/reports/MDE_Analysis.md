# MDE analysis

**Run:** 2026-12-01
**Script:** `experiments/calibration/mde_analysis.py`
**Input:** `datasets/audit/reports/endpoint_calibration.json` (830 queries, per-query rows)
**Output:** `datasets/audit/reports/mde_analysis.json`
**Status:** **the design as specified does not meet its power target**

---

## The result

| | |
|---|---|
| Endpoint | `gold_relative_coverage` at K=10 |
| Queries | 830 |
| Comparisons, Holm | 12 |
| Paired sd | **0.1682** |
| **MDE (paired, 80% power, α=0.05)** | **2.17 coverage points** |
| MDE if the unpaired variance were used | 3.75 points |
| Pre-declared minimum worth reporting | **2.0 points** |

**2.17 > 2.00.** By `mde_protocol.md` step 5, the design must change before any
experiment runs.

The unpaired comparison is worth stating: an incautious analysis would have
reported **3.75**, a 73% inflation, and concluded the design was far worse off than
it is. The paired variance is the correct one — the two conditions ran on the same
queries, and `correlation(B1, B3) = 0.666` confirms it.

## Why the MDE is this large

The endpoint is extremely skewed. B3's per-query coverage at K=10:

| Coverage | Queries | Share |
|---|---|---|
| **0.000** | **719** | **86.6%** |
| 0.125 – 0.500 | 75 | 9.0% |
| 0.500 – 0.833 | 30 | 3.6% |
| **1.000** | **29** | **3.5%** |

**757 of 830 queries have identical B1 and B3 coverage.** The paired differences
come from 42 queries where B3 wins and 31 where B1 does — 73 queries, 8.8% of the
sample, carrying the entire signal.

That is the arithmetic of a hard benchmark: on 86.6% of queries no retriever finds
any gold at all, so those queries cannot register an improvement, and on 3.5% both
retrievers already have everything, so those cannot either.

## The lever that does not help

`mde_protocol.md` lists "reduce the comparison count" as the preferred lever.
Measured:

| Comparisons | MDE |
|---|---|
| 3 | 1.89 |
| 6 | 2.05 |
| 12 | 2.17 |
| 21 | 2.26 |

Cutting from 12 to 3 comparisons — a 4× reduction in the family — buys **0.28
points**, and only reaches 2.0 by cutting to about four. The power is dominated by
the data, not by multiplicity.

**This is an important negative result about the protocol itself.**
`mde_protocol.md` asserts that reducing the comparison count is "usually the right
answer and cheap". Here it is neither. The protocol was written before the
variance was known, and the variance turned out to be the binding constraint.

## The four levers, tested rather than argued

`mde_protocol.md` names reducing the comparison count as the preferred lever. That
was tested and **failed** (table above: 12→3 comparisons buys 0.28 points). The
other three were tested too.

### Option A — stratify the analysis: tested, and it fails

The signal looked like it might concentrate. It does, by gold-document count:

| Stratum | n | mean Δ | sd | MDE if restricted to this stratum |
|---|---|---|---|---|
| 1 gold | 270 | +0.0259 | 0.2500 | **5.66** |
| 2 gold | 166 | +0.0060 | 0.1229 | **3.55** |
| 3 gold | 133 | +0.0075 | 0.1449 | **4.67** |
| 4+ gold | 261 | −0.0005 | 0.0698 | **1.61** |
| all | 830 | +0.0107 | 0.1682 | **2.17** |

**79% of the total paired delta comes from the 1-gold stratum** — and that stratum
has the *worst* MDE, 5.66, because single-gold coverage is binary and its sd is
0.25 against 0.168 overall. The best-powered stratum (4+) carries **−1.6%** of the
signal, i.e. none.

**Stratification concentrates the effect and destroys the power at the same time.**
Any analysis that restricted to a stratum would be strictly worse than the pooled
test. Recorded because it is the intuitively obvious fix and it is wrong.

### Option B — a less skewed metric: viable, costs the endpoint decision

`any_gold_retrieved` — binary, did this query retrieve at least one gold document —
has a 13.4% base rate at K=10 rather than a 7.0% mean with 86.6% structural zeros.
McNemar on the B1/B3 comparison gives B3-only 36, B1-only 22, exact **p = 0.087**:
a signal visible at n=830 on a metric far better behaved than mean coverage.

The cost is real: this changes the primary endpoint, and `endpoint_decision_gate.md`
requires a DECISIONS entry stating what earlier results it invalidates.

### Option C — repeat the conditions: does not help

The variance is between queries, not between runs. Both retrievers here are
deterministic on a fixed index; repeating gives the same answer. (This lever does
matter for the agent conditions — see ADR-010 — but it does not move this MDE.)

### Option D — accept the MDE: conditionally, see below

Legitimate only if the plausible effect exceeds 2.17 points. Not established.

## What this does not mean

**It does not mean ESAR does not work.** Nothing here tests ESAR. The MDE is a
property of the measurement instrument, and the instrument is coarse because the
benchmark is hard.

**It does not mean Phase 1 fails.** SPEC §16 asks whether there is a credible
experimental path, and this analysis closes off one path rather than all of them.
Option A and Option B are both live.

**It is exactly what this analysis exists to find.** Discovering it now costs a
day; discovering it in Week 6 costs the pilot.

## The finding that reframes all of the above

**This MDE is for the wrong comparison.**

Everything above measures the paired variance of **B3 − B1**: two unrelated
retrievers, one sparse and one hybrid, with a correlation of only 0.666. That is
not what the experiment tests. The experiment compares **B11 against B9 and B10**,
and those three share the same retriever, the same reranker, the same corpus and
the same model. Their paired differences should be far smaller.

MDE as a function of the paired sd the real experiment might have:

| Paired sd | MDE (m=12, 80% power) | Scenario |
|---|---|---|
| 0.1682 | 2.17 | as measured on B3−B1 |
| 0.1261 | 1.63 | 75% of it |
| 0.0841 | **1.08** | 50% |
| 0.0589 | **0.76** | 35% |
| 0.0420 | 0.54 | 25% |

**A shared-retriever comparison could plausibly have half the paired sd of two
different retrievers, and at half, the design is comfortably powered.**

So the honest reading is not "the design fails" but: **the design's power depends
on a quantity that cannot be measured until B9 exists, and the one available proxy
is an upper bound.**

## Recommendation

**Do not change the endpoint yet.** The case for Option B rests on a variance that
is probably not the one the experiment will have. Changing the primary endpoint —
a decision D-023 fixed one day ago — to fix a problem that may not exist would be
worse than the problem.

**Instead: build B9, and measure its paired variance against B10.** B9 and B10 are
the two cheapest conditions to build (a scratchpad agent and a docid blacklist,
per ADR-005), and a 150-query pilot of B9 vs B10 answers the only open question:

- If paired sd ≤ ~0.10, the MDE is under 1.3 points and **the design as specified
  stands**. D-023 survives unchanged.
- If paired sd stays near 0.17, the MDE is 2.17 and **Option B is required**, with
  D-023 reopened.

That measurement costs roughly **$30 in model calls and one day of implementation**,
against the alternative of redesigning the endpoint on an assumption.

**This is still a decision for the user, not this document.** What this document
establishes is that the obvious levers (fewer comparisons, stratification) do not
work, and that the remaining question is empirical rather than analytical.

## Caveats

- The design effect for the Holm family assumes one true alternative among the
  comparisons, the realistic case for a single method on one metric. A design with
  several real effects would be slightly better powered.
- The "2.0 points" threshold is a judgement, recorded in D-024 as such. A
  different threshold changes the verdict, not the measurement.
- All of this is B3-vs-B1 variance. The actual experiment compares B11 against B9
  and B10, whose paired variance may differ — B9 and B10 are much closer to each
  other than B1 and B3, so their paired sd is likely **smaller**, which would make
  the real MDE **better** than this estimate. That is a genuine reason for
  optimism and it is not measurable until B9 exists.
