# Dataset licence matrix

Feeds the `license_acknowledged` field of `configs/schema.json`, which is a
`const: true`. **That field may only be set after the corresponding row here is
filled**, because it asserts the licence was read — not that it is permissive.

**Status:** mostly unverified. Values below are what the project *believes*, with
the verification status stated. Anything marked `unverified` must be confirmed
before the corresponding dataset is used in a run.

---

## What is being asked

Three separate questions, routinely conflated:

| Question | Why it matters here |
|---|---|
| **May we use it?** | Whether a run is permitted at all |
| **May we redistribute it?** | Whether derived artefacts (docids, samples, indexes) may be committed or published |
| **May we publish results from it?** | Whether a number computed on it can appear in a paper |

The third is almost always yes and is almost never the one that causes trouble.
The second is the dangerous one, especially for benchmarks whose corpora are
web-scraped.

**Nothing in this repository redistributes a corpus.** `.gitignore` excludes
`datasets/`. But derived artefacts — pilot samples, per-query records containing
docids, index files — are a grey area that each licence treats differently, and
that is what this matrix is for.

---

## Matrix

| Dataset | Licence (believed) | Use | Redistribute | Publish results | Status |
|---|---|---|---|---|---|
| **BrowseComp-Plus** | not stated on the dataset card as read | assumed permitted | **unknown** — corpus is scraped web documents | assumed permitted | **unverified** |
| **MuSiQue** | **CC BY 4.0** (verified from the repository `LICENSE`) | permitted | **permitted with attribution** | permitted | **verified** |
| **HotpotQA** | **CC BY-SA 4.0** (SPEC §5.3) | permitted | **permitted with attribution and share-alike** | permitted | licence known; **share-alike scope unverified** |
| **AgenticRAGTracer** | not checked | — | — | — | **unverified** |
| **LongBench v2** | not checked | — | — | — | **unverified** |
| **DeepResearch Bench** | not checked | — | — | — | **unverified** |

## The HotpotQA row is the one that matters

SPEC §5.3 requires observing CC BY-SA 4.0. Share-alike is the obligation that
propagates: if a derived artefact contains HotpotQA content, the artefact may be
subject to share-alike, which is incompatible with this repository's Apache-2.0

**Specific open question:** do per-query records containing HotpotQA *docids and
answers* constitute a derivative work? The answer determines whether Phase 1
records for HotpotQA can be published alongside the code. This must be resolved
before any HotpotQA run, not after.

HotpotQA is priority 3 of 6 and is not a core benchmark for Phase 1, so the
resolution can wait until the benchmark is actually scheduled. It must not wait
past the scheduling.

## What "unverified" blocks

| Status | Blocks |
|---|---|
| `unverified` | Setting `license_acknowledged: true` in a config for that dataset |
| `known, scope unclear` (HotpotQA) | Committing derived artefacts that contain its content |

`configs/validate.py` enforces the boolean but cannot know whether the assertion
is honest. That gap is closed by this file and by review, not by the validator.

## Procedure to verify a row

1. Find the licence at the official source — the dataset card, the repository
   `LICENSE`, or the paper. Not a secondary description.
2. Record the SPDX id or the exact licence name.
3. Determine the three questions separately; do not infer redistribution from use.
4. Record where the answer came from: URL and date.
5. Update `configs/examples/*.json` `license_id` to match.

## Per-dataset notes

### BrowseComp-Plus

The Hugging Face card describes the corpus as roughly 100K web documents. Scraped
web text carries no single licence, and the card does not, as far as this project
has checked, state terms for redistribution of the corpus. **Checking this is
`A-04` in `audit_plan.md` and it is a Gate 2a prerequisite** — not because
redistribution is planned, but because derived artefacts are.

### MuSiQue — verified 2026-12-01

The official repository ships `LICENSE` as **Attribution 4.0 International**
(CC BY 4.0). That is a permissive-with-attribution licence, **not** share-alike —
so the derived-artefact problem that applies to HotpotQA does not apply here.

The paragraphs are Wikipedia text, which is itself CC BY-SA. The dataset's licence
covers the annotations and the compilation; the underlying article text keeps its
own terms. Since this project does not redistribute the corpus (`.gitignore`
excludes it) and will cite the source, this is compatible. Attribution to
MuSiQue and to Wikipedia is required.

### The four unchecked datasets

Not checked because they are not used in Phase 1 beyond metadata inspection
(`audit_plan.md` priority 3–6). Recording them as `unverified` rather than
omitting them is deliberate: an absent row reads as "no licence issue", and that
is the wrong default.
