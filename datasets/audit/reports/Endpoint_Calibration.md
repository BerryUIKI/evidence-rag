# Endpoint calibration v1

**Run:** 2026-12-01
**Script:** `experiments/calibration/endpoint_calibration.py`
**Report:** `datasets/audit/reports/endpoint_calibration.json`
**Queries:** 138 (all of shard `test-00005-of-00006`), 0 dropped

---

## The decision

**B3 gold recall at K = 10 is 0.0775. Band: low. Endpoint: `gold_relative_coverage`.**

| Band | Range | Selected |
|---|---|---|
| **low** | B3 recall@10 < 0.60 | ✅ **0.0775** |
| middle | 0.60 – 0.85 | |
| high | > 0.85 | |

Per `endpoint_decision_gate.md`, the low band means the headroom exists and a
coverage metric can show a difference. The reason is not that the baseline is bad
— it is that these queries are multi-hop riddles whose surface terms deliberately
do not appear in the answer documents (D-020).

## Measurements

### B1 — BM25

| K | mean recall | fraction at 1.0 | fraction at 0.0 |
|---|---|---|---|
| 5 | 0.0459 | 0.02 | 0.91 |
| 10 | 0.0594 | 0.04 | 0.89 |
| 20 | 0.0643 | 0.04 | 0.88 |
| 50 | 0.0970 | 0.06 | 0.83 |
| 100 | 0.1447 | 0.09 | 0.77 |

### B3 — hybrid BM25 + dense, reciprocal rank fusion

| K | mean recall | fraction at 1.0 | fraction at 0.0 |
|---|---|---|---|
| 5 | 0.0470 | 0.03 | 0.92 |
| 10 | 0.0775 | 0.04 | 0.86 |
| 20 | 0.0995 | 0.05 | 0.83 |
| 50 | 0.1604 | 0.11 | 0.77 |
| 100 | 0.2213 | 0.14 | 0.67 |

**Hybrid is 2.9× BM25 at K=10 and 1.5× at K=100.** The dense arm earns its place,
which is why B3 is the gate basis and B1 is not.

**Recall does not saturate anywhere up to K=100.** The highest point measured is
0.221 — 78% of gold documents remain unretrieved at K=100. There is no ceiling
problem at this query subset.

### Gold distribution

| Measure | Value |
|---|---|
| gold per query | mean **2.60**, median **2** |
| single-gold queries | **36.2%** (50 of 138) |

The 36% single-gold fraction is the one that constrains the endpoint: on those
queries coverage is binary. That is why the endpoint gate carries a middle band at
all, and why the low band being selected is a relief — on the middle or high band,
a metric that is 0-or-1 for a third of queries would have been nearly powerless.

## Caveats that limit this result

**1. 138 of 830 queries, one shard of six.** The band is measured on 16% of the
benchmark. The other five shards share an encoder and a corpus, so the distribution
should be similar, but it is unverified. Before the endpoint is fixed for Phase 1,
**the calibration should be re-run on all 830** — it costs about 13 minutes now
that both indexes exist.

**2. B3 here is not B3 as specified.** This run fused BM25 and dense with
reciprocal rank fusion and **did not rerank**. `configs/examples/b3_hybrid_rerank.json`
specifies a cross-encoder reranker as part of B3. Adding one can only raise B3's
recall, which would push the calibration *upward* — and the band boundary at 0.60
is far enough above 0.0775 that reranking would have to produce an eightfold
improvement to change the decision. **Unlikely, but not measured, and the report
should say so rather than imply B3 was run as configured.**

**3. The dense index reads the first 1,000 characters of each document** (D-022).
Given a 256-token model limit that is the whole of what the model sees either way,
but it is a property of every vector and it is recorded in `dense.json`.

**4. One model, one corpus, one encoder.** No sensitivity analysis. The band could
move under a different embedding model, and nothing here establishes that it would
not.

## What this unblocks

- The primary endpoint for Phase 1 is fixed: **`gold_relative_coverage`**.
- The MDE analysis (Week 3) can now use this run's per-query variance.
- The paired-analysis design in `evaluation_protocol.md` §5 has a concrete
  metric to pair on.

## Reproducing

```bash
# both indexes already exist under C:/tmp/bcp_index/
./.venv-gpu/Scripts/python.exe experiments/calibration/endpoint_calibration.py
./.venv-gpu/Scripts/python.exe experiments/calibration/endpoint_calibration.py --no-dense  # B1 only
```

Takes about 2.5 minutes for 138 queries with B3. The full 830 would be about 13.
