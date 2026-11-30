# Calibration

Week 2 endpoint calibration (SPEC §11 Task 7). Measures whether the coverage
endpoint has usable headroom before any condition is committed to it.

| File | Purpose |
|---|---|
| `endpoint_calibration.py` | Runs B1 and B3 at K ∈ {5,10,20,50,100}; applies the three-band gate |

## Prerequisites

Two indexes under `C:/tmp/bcp_index/` (not committed; see D-019 for why):

- `bm25.sqlite` — built by `evidence_rag.adapters.bm25_store.BM25Store.build`
  over the full 100,195-document corpus. **Built: 498 s, 4.4 GB.**
- `dense.npy` + `dense.json` — 384-dim L2-normalised embeddings from
  `all-MiniLM-L6-v2` over the first 1,000 characters of each document, built on
  GPU in **109 s** with `scripts/build_dense_index.py`. Required for B3, which is
  what the gate is defined on. See D-021 and D-022 — the storage is numpy, not
  SQLite, and the truncation is deliberate.

## Run

```bash
./.venv/Scripts/python.exe experiments/calibration/endpoint_calibration.py
./.venv/Scripts/python.exe experiments/calibration/endpoint_calibration.py --no-dense  # B1 only
```

## The gate

```
B3 gold recall at K=10    endpoint
< 0.60                    gold_relative_coverage
0.60 – 0.85               budget_to_full_coverage
> 0.85                    efficiency; shift weight to MuSiQue
```

**The gate is defined on B3, not B1.** B1's number says how hard the queries are
for a weak retriever; it says nothing about whether a strong one saturates the
metric, which is the question.

## Status

BM25 index built and B1 measured (mean recall@10 = 0.0594 over 138 queries —
see D-020). **B3 pending the dense index. The gate is not yet decidable.**
