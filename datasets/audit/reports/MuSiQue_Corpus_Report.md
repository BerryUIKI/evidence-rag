# MuSiQue open-domain corpus — build and verification

**Built:** 2026-12-01
**Builder:** `scripts/build_musique_corpus.py`
**Verification:** `datasets/audit/checks/musique_corpus_mapping.py`
**Reports:** `musique_corpus_manifest.json`, `musique_corpus_mapping.json`

---

## What was built

**139,416 distinct paragraphs**, indexed with the same `BM25Store` as
BrowseComp-Plus. Index 110 MB; build took 5 s to read plus index time.

| Split | Records | Paragraph slots | New distinct | Cumulative |
|---|---|---|---|---|
| ans_dev | 2,417 | 48,315 | 21,100 | 21,100 |
| ans_train | 19,938 | 398,724 | 80,862 | 101,962 |
| ans_test | 2,459 | 49,155 | 15,572 | 117,534 |
| full_dev | 4,834 | 96,626 | 3,656 | 121,190 |
| full_train | 39,876 | 797,413 | 14,669 | 135,859 |
| full_test | 4,918 | 98,310 | 3,557 | **139,416** |

Dedup key `(title, paragraph_text)`; docid is `mq-<sha256(key)[:16]>`, so a
rebuild produces identical ids.

**The number is higher than the earlier estimate** (105K, extrapolated from dev's
dedup ratio). The Full splits contribute paragraphs the Ans splits never show —
plus the dev/test splits that had not been read at estimate time. The estimate was
directionally right and quantitatively off by 33%.

## Verification: every gold paragraph maps

| Split | Gold paragraphs | Found | Coverage | Null support steps |
|---|---|---|---|---|
| full_dev | 9,133 | 9,133 | **1.000000** | 3,675 |
| full_train | 63,885 | 63,885 | **1.000000** | 29,341 |
| ans_dev | 6,404 | 6,404 | **1.000000** | 0 |
| ans_train | 46,613 | 46,613 | **1.000000** | 0 |

**126,035 gold paragraphs, all present. Zero missing.**

## Two findings from the verification

### 1. Unanswerable records encode missing support as `null`, not as an absent field

Every one of the 2,417 unanswerable Full-dev records has **at least one
`paragraph_support_idx: null`** (3,675 such steps in dev, 29,341 in train). The
answerable halves have none.

**That is how MuSiQue encodes "this hop has no supporting paragraph in the supplied
list."** It is the contrast mechanism itself, made explicit in the data rather than
left implicit in the answer string.

This was not visible from the earlier Full audit, which counted decomposition
*length* and never inspected the index values. The first run of this script crashed
on the nulls — `'>=' not supported between NoneType and int` — and that crash was
the discovery.

**Consequence for the schema:** `evidence_state_schema_v0.json`'s `depends_on` and
`supported_claims[].evidence_ids` have no representation for "a hop that cannot be
supported". A contrast question is exactly that case, and it is the case the
benchmark was chosen for. The schema needs a way to record an unsupportable hop
before MuSiQue contrast questions can be modelled.

### 2. `is_supporting` and the decomposition agree perfectly

The dataset carries **two independent annotations** of what supports a question:
the per-paragraph `is_supporting` flag, and the decomposition's
`paragraph_support_idx`. Checked against each other on **all 67,065 records**:

**Zero mismatches.** Every record where both are present has identical index sets.

That matters because a corpus builder that trusted only one annotation would
inherit whatever the other says. Both were checked, and they are the same thing.

### 3. Not every record has complete gold — and that is correct

`records_with_all_gold_present` is 4,293 of 4,834 in Full-dev, not 4,834. The 541
difference is exactly the count of records with **zero** supporting paragraphs
(`is_supporting` count distribution has a `0: 541` bucket).

Those are unanswerable records where *every* hop is null. They are not a corpus
defect; they are the strongest contrast cases, where nothing in the supplied
paragraphs supports any step of the question.

## What this does and does not establish

**Establishes:** the corpus is complete with respect to every gold annotation in
the dataset, both annotators agree, and the docid scheme is deterministic.

**Does not establish:**

- **That the corpus is a good retrieval task.** It was built from the paragraphs
  the dataset happens to contain — roughly 139K of them, all selected because some
  question needed them or some distractor was drawn from them. A genuine open-domain
  corpus would be far larger and mostly irrelevant. This is a *closed* corpus of
  dataset-derived paragraphs, which is comparable in shape to BrowseComp-Plus but
  easier in the same way BCP is: the negatives were mined around the questions.
- **That retrieval difficulty matches the reading task.** In the reading task there
  are exactly 18 distractors. Here there are 139,416 candidates. Those are very
  different problems and the calibration will show by how much.
- **Anything about the test splits.** Still unlabelled; still unusable for
  evaluation.

## Next

The corpus is ready for the same K-curve calibration that was run on
BrowseComp-Plus. Running it answers a question the project cannot currently
answer: **does MuSiQue have headroom on this corpus, or does it saturate like the
20-paragraph reading version would have?**

Until that is measured, MuSiQue's endpoint band is unknown and its gold counts are
different from BCP's (2.65 paragraphs against 2.90 documents), so the
`gold_relative_coverage` endpoint will need its own calibration rather than inheriting
BCP's.
