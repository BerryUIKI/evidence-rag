# Dataset audit v1 — BrowseComp-Plus decodability

**Run:** 2026-11-30
**Check:** `datasets/audit/checks/bcp_decode.py`
**Report:** `datasets/audit/reports/bcp_decode.json`
**Scope:** one shard (`test-00005-of-00006.parquet`), 138 records — the full shard.
Not a sample: the shard was read end to end.

---

## Result

**All five decodability checks pass on 138 of 138 records.**

| Check | Result |
|---|---|
| B-BCP-01 — query decodes to readable text | 138 pass, 0 fail |
| B-BCP-02 — answer decodes to a plausible short answer | 138 pass, 0 fail |
| B-BCP-03 — doc fields decode to docids | 138 pass, 0 fail |
| B-BCP-04 — docids unique within each list | 138 pass, 0 fail |
| B-BCP-05 — gold doc text and url decode | 138 pass, 0 fail |

The scheme is the benchmark's own, reimplemented from
`texttron/BrowseComp-Plus:scripts_build_index/decrypt_dataset.py`: base64 decode,
then XOR against a repeating key of repeated SHA-256(canary). The canary is a
"do not train on this" marker, not a secret — using it is the intended access path.

## Gate 2a status: **partial**

| Gate 2a criterion | Status |
|---|---|
| Obfuscated fields decode cleanly | **Met** — 138/138 on five checks |
| Decoded identifiers map onto the corpus at 100% | **Not checked** — needs the 2.78 GB corpus download |
| Index buildable by someone who did not write the steps | **Not checked** |
| Official metric vocabulary and harness in use | **Met by design** — `evaluation_protocol.md` §2 names the benchmark's metrics |

**Gate 2a does not pass yet**, and the remaining criteria are the expensive ones.
The credential-critical risk — "can we even read this dataset?" — is now settled.

## What the audit measured incidentally

The same pass produced the distributions the endpoint gate needs
(`audit_plan.md` checks C-01 and C-02), from 138 real records:

| Measure | Mean | Median | Min | Max |
|---|---|---|---|---|
| gold docs per query | 2.60 | 2 | 1 | 9 |
| evidence docs per query | 6.48 | 6 | 2 | 12 |
| negative docs per query | 76.99 | 76 | 3 | 183 |

Gold-document count distribution:

| gold docs | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| queries | 50 | 28 | 28 | 12 | 9 | 4 | 5 | 1 | 1 |

### Three findings that change what the Week 2 endpoint gate should do

**1. Gold counts are far more skewed than the spec's "≈2.9 average" implies.**
36% of queries have exactly one gold document; the median is 2, not 3. **A
single-gold query makes coverage a binary outcome** — recall is 0 or 1, with
nothing in between. That compresses the effective sample size much further than
`endpoint_decision_gate.md` assumed, and it argues for the middle decision band
(budget-to-full-coverage) being the likely outcome rather than the pessimistic one.

**2. `gold_docs` is a strict subset of `evidence_docs` — overlap is 1.0 on every
record.** This was not stated anywhere in the spec and it matters:
"complete coverage" is unambiguous only if it means complete *gold* coverage, since
"complete evidence coverage" would be a strictly larger and different target.
`schemas/per_query_result.json` already stores both fields separately, so no schema
change is needed — but `evaluation_protocol.md` §2.2 must say **gold**, not
"evidence", explicitly.

**3. The first version of check B-BCP-04 was wrong, and the data said so.** It
unioned the three doc lists and failed all 138 records with 2–4 "duplicates" each.
The duplicates were gold documents reappearing in `evidence_docs` — the intended
design, not a defect. The check now tests uniqueness *within* each list. The
failure was informative: it is how finding 2 was discovered.

## What this does not establish

- **That the other five shards behave the same.** They share a schema and an
  encoder, so divergence is unlikely, but it is unverified. A full-corpus decode
  pass would settle it and is part of the index build anyway.
- **That decoded docids map onto the corpus.** That is the real Gate 2a criterion
  and it needs the corpus.
- **That gold annotations are correct.** The audit counts them; nothing here
  samples them. `audit_plan.md` records that annotation quality is a separate
  manual read.
- **Anything about MuSiQue.** Gate 2b is untouched.

## Reproducing

The shard is not committed (`.gitignore` excludes `datasets/`). To reproduce:

```bash
./.venv/Scripts/python.exe -c "from huggingface_hub import hf_hub_download; \
  hf_hub_download('Tevatron/browsecomp-plus', 'data/test-00005-of-00006.parquet', \
  repo_type='dataset', local_dir='C:/tmp/bcp_probe')"

./.venv/Scripts/python.exe datasets/audit/checks/bcp_decode.py \
  --rows 200 --shard-dir "C:/tmp/bcp_probe/data"
```

The check is written to be run by someone who did not write it (audit B-BCP-06):
it takes the shard directory as an argument, writes a JSON report, and exits
non-zero on any failure.
