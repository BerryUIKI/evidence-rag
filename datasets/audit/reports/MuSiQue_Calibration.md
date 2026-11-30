# MuSiQue endpoint calibration

**Run:** 2026-12-01
**Script:** `experiments/calibration/musique_calibration.py`
**Report:** `datasets/audit/reports/musique_endpoint_calibration.json`
**Queries:** 2,417 answerable records of MuSiQue-Full dev (2,417 contrast records skipped)

---

## The result

| Band | Range | Selected |
|---|---|---|
| **low** | B3 recall@10 < 0.60 | ✅ **0.4887** |
| middle | 0.60 – 0.85 | ← closes at 0.60, and B3 is at K=20 |
| high | > 0.85 | |

**B3 gold recall at K=10 is 0.4887 → band `low` → endpoint `gold_relative_coverage`,
unchanged from BrowseComp-Plus.**

**But the margin is thin and worth stating.** B3 hits **0.5592 at K=20** — 0.041
below the middle-band boundary. And at K=50 it is 0.6329, inside the middle band.
The band selection is defined at K=10, so the low band is correct by the rule, but
the honest reading is that **MuSiQue sits near the boundary, not comfortably below
it.**

## Measurements

### B1 — BM25

| K | mean recall | at 1.0 | at 0.0 |
|---|---|---|---|
| 5 | 0.3732 | 0.07 | 0.25 |
| 10 | 0.4256 | 0.10 | 0.19 |
| 20 | 0.4756 | 0.14 | 0.14 |
| 50 | 0.5383 | 0.19 | 0.09 |
| 100 | 0.5825 | 0.24 | 0.06 |

### B3 — hybrid BM25 + dense, RRF

| K | mean recall | at 1.0 | at 0.0 |
|---|---|---|---|
| 5 | 0.4109 | 0.08 | 0.19 |
| 10 | **0.4887** | 0.14 | 0.11 |
| 20 | 0.5592 | 0.19 | 0.06 |
| 50 | 0.6329 | 0.28 | 0.03 |
| 100 | 0.6695 | 0.33 | 0.02 |

**Hybrid is 1.15× BM25 at K=10 and 1.15× at K=100** — a much smaller lift than on
BrowseComp-Plus (1.18× at K=10, 1.54× at K=100). On MuSiQue the dense arm adds
little, because BM25 already gets 0.43 by matching the question's content words
against short paragraphs.

## The two benchmarks are not the same problem

| | BrowseComp-Plus | MuSiQue |
|---|---|---|
| Corpus | 100,195 documents | 139,416 paragraphs |
| B3 recall@10 | **0.0703** | **0.4887** |
| Gold per query | mean 2.90, **32.5% single-gold** | mean 2.65, **0% single-gold** |
| Gold = hop structure | no | **yes, exactly (2/3/4)** |
| B3 reaches 1.0 at | 3.5% of queries | 14% of queries |

**BCP is 7× harder at K=10.** The reason is structural, not incidental: BCP queries
are multi-hop riddles whose surface terms deliberately do not appear in the answer
documents, while MuSiQue's supporting paragraphs restate enough of the question that
BM25 finds a third of them by lexical match alone.

**That is a finding about the benchmark pair, and it changes what a "pooled"
result would mean.** SPEC §4.3 forbids aggregating across environments; this makes
the prohibition quantitative. A method that improves BCP by 3 points and MuSiQue by
1 point has not "improved by 2 on average" — it has done two different things at two
different difficulty levels.

## Gold counts differ in kind, not just in mean

**MuSiQue has no single-gold queries at all.** Its gold count equals its hop count
exactly: 1,252 two-hop, 760 three-hop, 405 four-hop. Every query is missing at
least one supporting paragraph even when fully solved, which is what a hop structure
means.

**BrowseComp-Plus has 32.5% single-gold queries**, where coverage is binary. That
asymmetry is why BCP's MDE was so wide (D-024: 86.6% of queries at zero coverage)
and why MuSiQue's will not be: its per-query outcome takes 3–5 discrete values
instead of 2.

**Consequence for the MDE:** the BCP analysis does not transfer. MuSiQue needs its
own, and it will be better-powered for the same number of queries because its
outcomes are less degenerate.

## Caveats

**1. B3 here is fused but not reranked**, same as the BCP run. `configs/examples/`
specifies a cross-encoder. Reranking can only raise recall, which would push
MuSiQue's K=10 figure further toward the 0.60 boundary — potentially across it. **The
band decision for MuSiQue is the one most likely to flip when B3 is built properly**,
and that should be checked before Phase 1 fixes the endpoint per benchmark.

**2. The corpus is dataset-derived** (D-029): 139K paragraphs, every one present
because some question needed it. Retrieval difficulty is therefore easier than an
unrestricted MuSiQue corpus would be, in a way that is not measurable from these
numbers.

**3. The 2,417 contrast records were skipped**, correctly. Their support indices are
null by construction, so coverage is undefined.

**4. Dev only.** Test is unlabelled (D-027).

## What this changes

- **Endpoint stays `gold_relative_coverage` for MuSiQue** — the low band selects the
  same endpoint as BCP, so the two-benchmark design does not split into two
  endpoints.
- **But the two calibrations must be reported separately and their bands stated
  separately**, because MuSiQue is near a boundary BCP is nowhere near.
- **MuSiQue's MDE will be computed on its own variance**, which the per-query rows
  in the report now support.
