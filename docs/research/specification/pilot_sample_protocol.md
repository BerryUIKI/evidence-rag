# Pilot sample protocol

Executable form of SPEC §11 Week 3 Task 9. Produces `pilot_sample.json`, which is
**frozen** once written.

**The freeze is the point.** An unfrozen pilot subset is indistinguishable from
post-hoc selection, and defending the choice after the fact costs more than
freezing it now. SPEC §11 Week 3 states this; this file is the procedure.

---

## Rules

1. The sample is drawn **once**, in Week 3, before any baseline runs on it.
2. The selection rule, the seed, and the SHA-256 of the resulting file are
   recorded.
3. The file is not modified afterwards. Any change requires a `DECISIONS.md`
   entry naming the reason and which earlier results it invalidates.
4. The SHA-256 appears in `Pilot_Experiment_Report.md`, so a reader can verify
   the reported run used the frozen sample.

## Why stratified, and by what

A uniform random sample of 150 queries would be dominated by whatever hop
distribution the benchmark has, which for MuSiQue means mostly 2-hop and thin
3-hop and 4-hop cells. Since SPEC §10 requires hop-stratified reporting, an
unstratified sample guarantees that some strata are too thin to report and the
stratification becomes decorative.

| Benchmark | Stratify by | Levels | Why |
|---|---|---|---|
| **MuSiQue** | `hop_count` | 2, 3, 4 | Directly matches the required stratification |
| **BrowseComp-Plus** | gold-document count | 1–2, 3, 4+ | No hop structure; gold count is the proxy for how much evidence must be gathered, which is what the coverage endpoint is sensitive to |

**BrowseComp-Plus has no hop count** (`query.hop_count` is null for it, per
`schemas/per_query_result.json`). Stratifying it by gold count is a proxy, and
the report must name it as a proxy rather than implying an equivalence.

## Sample size

150 per benchmark, per SPEC §11 Task 7's calibration subset.

**The calibration subset and the pilot sample are not the same object.** The
calibration (Week 2) uses 150 queries to measure headroom; the pilot (Week 5)
uses a frozen subset to compare conditions. If they overlap, the calibration's
B1/B3 results partially pre-determine the pilot's B1/B3 results — which is not
fatal, since those are not the hypothesis tests, but it must be recorded. The
cleaner option is disjoint draws with the same rule; the choice belongs in
`DECISIONS.md` at the time the second draw is made.

## Allocation

Proportional to stratum size, with a floor:

```
per_stratum = max(floor, round(150 * stratum_size / total_size))
```

`floor = 30`. The floor is set by `evaluation_protocol.md` §4.2: a stratum with
fewer than 30 queries is reported as descriptive rather than as a test, and
allocating below the floor produces a stratum that cannot be reported at all.

**If the floors do not sum to 150, the floors win and the total grows.** Reporting
a usable 4-hop stratum matters more than hitting exactly 150.

## Procedure

```text
1. Load the benchmark's evaluation split.
2. Filter to records with usable evidence annotations
   (gold_available == true; hop_count present for MuSiQue).
3. For each stratum, sort by query_id (stable, deterministic).
4. Draw floor(n_stratum) with random.Random(seed) — a documented PRNG,
   not the platform default.
5. Record: seed, rule version, per-stratum counts, the drawn ids,
   and the SHA-256 over the canonical JSON serialisation.
6. Write pilot_sample.json. Do not touch it again.
```

Step 3 matters: sorting by id before drawing makes the sample a deterministic
function of `(seed, rule version, dataset version)` and nothing else. Drawing from
an unsorted or nondeterministically ordered list makes the same seed produce
different samples on different machines.

## File shape

```json
{
  "sample_id": "bcp-pilot-v1",
  "benchmark": "browsecomp_plus",
  "dataset_version": "<revision>",
  "rule_version": "1",
  "seed": <int>,
  "created": "<ISO-8601>",
  "strata_key": "gold_doc_count",
  "strata": { "1-2": 0, "3": 0, "4+": 0 },
  "query_ids": ["..."],
  "sha256": "<over query_ids canonical JSON>"
}
```

The hash covers `query_ids` in sorted order, not the whole file — so that adding
a note later does not invalidate the hash that the report quotes.

## What is not decided here

- **Whether the calibration and pilot samples are disjoint.** See "Sample size"
  above. Decision deferred to the time of the second draw, recorded in
  `DECISIONS.md`.
- **The exact stratum boundaries for BrowseComp-Plus gold count.** The 1–2 / 3 /
  4+ split is a starting proposal; it should be adjusted after the Week 2 audit
  reports the actual gold-count distribution, which is not yet known beyond the
  ≈2.9 average.
