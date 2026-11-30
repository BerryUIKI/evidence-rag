# Gate 2a evidence — BrowseComp-Plus docid mapping

**Run:** 2026-11-30
**Check:** `datasets/audit/checks/bcp_docid_mapping.py`
**Report:** `datasets/audit/reports/bcp_docid_mapping.json`
**Scope:** all 138 query records of shard `test-00005-of-00006` against the **full**
corpus (all 7 shards, 100,195 documents). Not a sample of the corpus — every
document id was loaded.

---

## Result

**Every decoded docid maps onto the corpus. 11,877 of 11,877.**

| List | Documents checked | Found | Coverage | Missing |
|---|---|---|---|---|
| `gold_docs` | 359 | 359 | **1.000000** | 0 |
| `evidence_docs` | 894 | 894 | **1.000000** | 0 |
| `negative_docs` | 10,624 | 10,624 | **1.000000** | 0 |

- Queries with **complete gold** present in the corpus: **138 / 138**
- Queries with **complete evidence** present in the corpus: **138 / 138**
- Distinct missing docids: **0**

## The corpus figure checks out too

| Measure | Value |
|---|---|
| Corpus files | 7 parquet shards, 1.76 GB compressed |
| Corpus documents read | **100,195** |
| Unique docids | 100,195 — no duplicates across shards |

The 100,195 matches SPEC §5.1 exactly, and the absence of cross-shard duplicate
docids means the corpus is a genuine flat index rather than seven overlapping
partitions.

## A finding about the corpus side, which simplifies everything downstream

**Corpus-side docids are plaintext.** Only the query-side fields are obfuscated;
`docid`, `text` and `url` in the corpus file need no decoding at all. The first
corpus row read was `docid: 5412` with a readable `text` and `https://` url.

This was not stated in the specification or the dataset card, and it matters:

- The index build does not need a decode step. Only the query side does.
- Cross-checking a gold docid against a retrieved document is a plain string
  comparison, not a decode-then-compare.
- It explains why decoded query-side docids look like `97206` — a small integer as
  a string — rather than the base64-looking tokens in the obfuscated fields.

## Gate 2a: status

| Gate 2a criterion | Status |
|---|---|
| Obfuscated fields decode cleanly | **Met** — 138/138 on five checks (`BCP_Decode_Report.md`) |
| Decoded identifiers map onto the corpus at 100% on a verified sample | **Met** — 11,877/11,877, full corpus |
| The index is buildable by someone who did not write the steps | **Not done** — the remaining criterion |
| Official metric vocabulary and harness in use | **Met by design** — `evaluation_protocol.md` §2 names the benchmark's metrics |

**Gate 2a is one criterion from passing**, and the remaining one is procedural
rather than technical.

## What changed in the plan because of this

**Nothing about the endpoint, but a great deal about what is now possible.** The
mapping check was the blocking dependency for three things:

1. **The Week 2 K-curve calibration** can now run — it needs a document store and
   document-level gold, both of which are confirmed to exist and line up.
2. **The index build** can proceed without a decode step on the corpus side.
3. **The coverage metric** is now known to be well-defined: `gold_docs ⊆ corpus` on
   every record, so recall has a real denominator.

Before this check, all three were conditional on the mapping being correct. One
missing docid anywhere would have put a ceiling below 1.0 on that query's coverage
and made the per-query distribution subtly wrong in a way no analysis could repair.

## The honest limits of this evidence

- **138 of 830 queries.** One shard of six. The other five share an encoder and a
  corpus, so divergence is unlikely, but it is unverified. A full-corpus decode
  pass over all 830 would settle it, and is worth doing as part of the index build
  rather than as a separate exercise.
- **The corpus is complete but its content is unverified.** That a docid exists
  says nothing about whether its text is intact, whether the url still resolves, or
  whether the document is what the gold annotation intends.
- **Gold annotation quality is still unsampled.** This check confirms that every
  gold docid *exists*; it says nothing about whether it *should* be gold.
- **MuSiQue is untouched.** Gate 2b has not been started.

## Reproducing

The corpus is not committed (`/datasets/` is ignored; 1.76 GB and licensed).

```bash
./.venv/Scripts/python.exe -c "from huggingface_hub import snapshot_download; \
  snapshot_download('Tevatron/browsecomp-plus-corpus', repo_type='dataset', \
  local_dir='C:/tmp/bcp_corpus', allow_patterns='data/*.parquet')"

./.venv/Scripts/python.exe datasets/audit/checks/bcp_docid_mapping.py \
  --corpus-dir "C:/tmp/bcp_corpus/data" --shard-dir "C:/tmp/bcp_probe/data"
```

Takes about a minute for the download, about a minute to read 100K docids, and
exits non-zero if any docid is missing.
