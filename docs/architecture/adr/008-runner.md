# ADR-008 — Append-only JSONL, resumable by key

**Status:** Accepted
**Date:** 2026-11-30
**Decides:** A-08
**Satisfies:** C-2, C-10

## Context

A full run is 12,920 condition-queries, or 38,760 with repeats. It will fail
partway at least once. C-10 requires that failed runs be preserved; C-2 requires
that every evaluated query produce a valid record.

The register's four criteria: resumability, determinism boundary, concurrency
correctness, and failure isolation.

## Decision

**Append-only JSONL, one file per (benchmark, condition, run), resumed by key.**

```
experiments/<benchmark>/<condition>/<run_id>.jsonl
```

- One line per record, written with a single `write()` call.
- The file is **never rewritten**. Resume appends the missing keys.
- `(comparison_group_id, baseline_id, variant_id, repeat_index)` is the resume key.
- A failed query writes a record with `stop.reason: "error"`, so it is *present*
  rather than missing — which is what makes C-10 and C-2 compatible.

### Concurrency

One writer per file. Parallelism across conditions and across queries is achieved
by partitioning: each worker owns a disjoint set of resume keys and writes to its
own file. Results for a condition are the concatenation of its files at analysis
time, not a merge during the run.

**This is why the format is JSONL and not a database.** A single-writer SQLite
table would either serialise all workers or require careful transaction
handling. Appending a line to a file owned by one worker is correct by
construction, and a partial line at the end of a crashed run is detectable (it
does not parse) and truncatable.

### Failure isolation

| Failure | Behaviour |
|---|---|
| One query raises | Record written with `stop.reason: "error"`, run continues |
| Process dies | Resume appends missing keys; the truncated final line is dropped |
| Model API down | Retried per ADR-004's client; after retries exhausted, recorded as error |
| Budget exceeded | Record written with `budget_exceeded: true` (ADR-006), run continues |

None of these abort the run, and none of them lose a record.

## The determinism boundary

Criterion 2 asked whether a fixed seed produces identical output. **It does not**,
and the runner does not pretend otherwise:

- The seed controls everything purely local: sampling, ordering, tie-breaking.
- The seed cannot control model output. `execution.deterministic: false` is the
  honest value for any condition containing an LLM call.
- With the response cache warm (ADR-004), a re-run reproduces exactly — but that
  is a cache, not determinism, and the distinction is recorded in ADR-004.

**What the runner guarantees:** same config + same seeds + warm cache → identical
records. Same config + cold cache → statistically similar records, not identical
ones. The latter is why ADR-010 adopts repeats.

## Consequences

**Positive.** A run that fails at 80% costs the remaining 20% to finish, not
100%.

**Positive.** Records are human-inspectable with `jq` and appendable from any
worker without coordination.

**Negative.** No query index. Finding "the record for query X under condition Y"
means scanning one file — which at 3,230 lines is instant.

**Negative.** Analysis stage must concatenate files and detect truncated final
lines. That is ten lines of code and is specified in INV-17's validation step:
each line must parse and validate individually, and a trailing unparseable line is
dropped with a count reported.

**Foreclosed.** Any design where the runner holds results in memory and writes at
the end. That design loses everything on a crash, which is the common case for a
run of this size.
