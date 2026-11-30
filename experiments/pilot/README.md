# Pilot

The B9 / B10 paired-variance measurement D-024 requires before the endpoint
decision can be finalised.

| File | Purpose |
|---|---|
| `run_b9_b10_pilot.py` | Runs B9 and B10 on N queries, reports the paired sd |

## Why this exists

D-024 measured the MDE on **B3 − B1**, two unrelated retrievers. The experiment
compares **B11 against B9 and B10**, which share retriever, reranker, corpus and
model. Their paired variance determines the real MDE, and it cannot be estimated
from B1/B3 data:

| paired sd | MDE (m=12) | consequence |
|---|---|---|
| ≤ 0.10 | < 1.3 | D-023 stands, endpoint unchanged |
| ≈ 0.17 | ≈ 2.17 | Option B required, D-023 reopened |

## Run

```bash
export ANTHROPIC_API_KEY=...
./.venv/Scripts/python.exe experiments/pilot/run_b9_b10_pilot.py --queries 150
```

About $30 in model calls at Opus 5.5 rates for 150 queries × 2 conditions × up to
3 rounds. The response cache (ADR-004) makes a re-run nearly free.

## It refuses to run without a model

The measured quantity is variance **between conditions**. A stub decision function
makes every condition behave identically, so the paired sd would be exactly 0 —
which would certify the design as superbly powered. That is the worst possible
failure for this measurement, so the script exits with a message rather than
degrading.

## Status

**Blocked: no credentials on this machine.** The script is written, its code path
is verified to reach the API, and `evidence_rag/tests/test_loop_contract.py`
covers the loop contract without a model. What has not happened is the
measurement.
