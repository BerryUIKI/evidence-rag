# Endpoint calibration v1

**Run:** 2026-12-01
**Script:** `experiments/calibration/endpoint_calibration.py`
**Report:** `datasets/audit/reports/endpoint_calibration.json`
**Queries:** **830 — the entire benchmark.** An earlier run on 138 queries (one
shard) produced the same band and is superseded; its numbers are kept in the
git history.

---

## The decision

**B3 gold recall at K = 10 is 0.0703 on all 830 queries. Band: low. Endpoint:
`gold_relative_coverage`.**

| Band | Range | Selected |
|---|---|---|
| **low** | B3 recall@10 < 0.60 | ✅ **0.0703** |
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
| 5 | 0.0489 | 0.02 | 0.90 |
| 10 | 0.0596 | 0.03 | 0.88 |
| 20 | 0.0760 | 0.04 | 0.85 |
| 50 | 0.1093 | 0.05 | 0.79 |
| 100 | 0.1386 | 0.07 | 0.74 |

### B3 — hybrid BM25 + dense, reciprocal rank fusion

| K | mean recall | fraction at 1.0 | fraction at 0.0 |
|---|---|---|---|
| 5 | 0.0450 | 0.02 | 0.92 |
| 10 | 0.0703 | 0.03 | 0.87 |
| 20 | 0.0964 | 0.05 | 0.82 |
| 50 | 0.1520 | 0.09 | 0.74 |
| 100 | 0.2135 | 0.13 | 0.65 |

**Hybrid is 1.18× BM25 at K=10 and 1.54× at K=100.** The dense arm earns its
place, which is why B3 is the gate basis and B1 is not — but the margin at K=10 is
narrow, and that is worth noting rather than rounding away.

**Recall does not saturate anywhere up to K=100.** The highest point on the full
benchmark is 0.214 — **79% of gold documents remain unretrieved at K=100.** There
is no ceiling problem anywhere near the operating range.

### Gold distribution

| Measure | Value |
|---|---|
| gold per query | mean **2.90**, median **2** |
| single-gold queries | **32.5%** (270 of 830) |

The mean of 2.90 matches SPEC §5.1's quoted figure exactly, which was derived from
this same benchmark — a useful confirmation that the decode and the gold extraction
are correct end to end.

The 32.5% single-gold fraction is the one that constrains the endpoint: on those
queries coverage is binary. That is why the endpoint gate carries a middle band at
all, and why the low band being selected is a relief — on the middle or high band,
a metric that is 0-or-1 for a third of queries would have been nearly powerless.

## Caveats that limit this result

**1. ~~138 of 830 queries~~ — resolved.** The run above is the full benchmark, all
six shards. The 138-query run reached the same band, which is the outcome a
sufficient sample should produce; the full run is the one that stands.

**2. B3 here is not B3 as specified.** This run fused BM25 and dense with
reciprocal rank fusion and **did not rerank**. `configs/examples/b3_hybrid_rerank.json`
specifies a cross-encoder reranker as part of B3. Adding one can only raise B3's
recall, which would push the calibration *upward* — and the band boundary at 0.60
is far enough above 0.0703 that reranking would have to produce an
**eightfold** improvement to change the decision. Unlikely, but not measured, and
the report should say so rather than imply B3 was run as configured.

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
