# Dataset audit plan

Executable form of SPEC §5.8 and §11 Week 2. Produces the four audit
deliverables and provides the evidence for Gate 2a and 2b.

**Scope discipline from SPEC §15 Task 2:** "Do not download every large corpus
blindly. Start with metadata, sample records, and storage estimates." The plan
below is ordered so that the cheap checks that can invalidate a benchmark happen
before the expensive ones.

---

## Ordering principle

Checks are ordered by **(cost of the check) ÷ (cost of discovering the problem
late)**. The obfuscation check costs minutes and gates everything downstream;
the full index build costs hours and gates nothing else.

| Phase | Checks | Cost |
|---|---|---|
| **A. Metadata** | Access, version, licence, schema shape | Minutes |
| **B. Sample records** | Decode, parse, map ids | An hour |
| **C. Distribution** | Gold counts, hop counts, missing records | An hour |
| **D. Full materialisation** | Downloads, index build | Hours, only if A–C pass |

---

## A. Metadata checks — all six datasets

| ID | Check | Pass criterion |
|---|---|---|
| `A-01` | Official download reachable | URL resolves from the registry; no credential required |
| `A-02` | Version identified | A commit, revision, or release tag — not a floating branch |
| `A-03` | Licence identified and read | SPDX id or equivalent recorded in `license_matrix.md` |
| `A-04` | Redistribution rights determined | Whether the corpus may be redistributed, or only used |
| `A-05` | Splits exist and are named | train / dev / test identified, or the absence stated |
| `A-06` | Storage estimate | Bytes, from metadata or a partial download — not a guess |

`A-04` feeds `configs/schema.json` `dataset.license_acknowledged`, which is a
`const: true` field. **The acknowledgement must be backed by a row in
`license_matrix.md`**, not by a sense that "it's public".

---

## B. Sample-record checks — the expensive-early ones

### B-BCP: BrowseComp-Plus decoding

**This is Gate 2a's first requirement and the single highest-risk check in the
plan.** All fields except `query_id` are obfuscated (SPEC §5.1). Until they
decode, nothing downstream is possible.

| ID | Check | Pass criterion |
|---|---|---|
| `B-BCP-01` | `query` decodes | Produces readable natural-language questions on a sample of 50 |
| `B-BCP-02` | `answer` decodes | Produces strings that look like answers to the decoded queries |
| `B-BCP-03` | `gold_docs`, `evidence_docs`, `negative_docs` decode to docids | Docid strings recovered |
| `B-BCP-04` | **Decoded docids map onto the corpus** | 100% of decoded docids from 20 queries found in the corpus. **Gate 2a criterion** |
| `B-BCP-05` | Corpus documents decode | `docid`, `text`, `url` recoverable for a sample of 100 |
| `B-BCP-06` | Decoding is documented and re-runnable | A second person can reproduce it from the written steps |

If `B-BCP-04` fails at any rate above zero, stop: the benchmark's evidence
annotations cannot be used for a coverage endpoint, and that is a Gate 2a
failure rather than a preprocessing annoyance.

`B-BCP-06` is not a formality. The decode must be re-runnable by someone who did
not write it, because every later number depends on it.

### B-MuSiQue: supporting-fact structure

| ID | Check | Pass criterion |
|---|---|---|
| `B-MQ-01` | Supporting-fact decompositions parse | Every question's `question_decomposition` parses without error |
| `B-MQ-02` | Hop count derivable | Derivable from the decomposition and matching the `hop_count` field where both exist |
| `B-MQ-03` | Paragraphs map to a corpus | The answer paragraphs are retrievable from a defined index |
| `B-MQ-04` | Contrast questions identifiable | MuSiQue-Full's unanswerable questions are distinguishable from answerable ones |
| `B-MQ-05` | Gold evidence defined | Whether gold = supporting paragraphs, and whether that is the right unit for a coverage endpoint |

`B-MQ-05` is a real question, not a check: MuSiQue annotates *paragraphs*, and
whether paragraph-level gold supports a document-level coverage metric is exactly
the kind of thing that looks fine until the metric is computed.

---

## C. Distribution checks

| ID | Dataset | Check | Why it matters |
|---|---|---|---|
| `C-01` | BCP | Gold-document count per query: mean, full distribution | 2.9 average is known; the distribution is not, and the endpoint gate and the pilot stratification both depend on it |
| `C-02` | BCP | Evidence-document count per query, and its relation to gold | §5.1 distinguishes ≈6.1 evidence from ≈2.9 gold; if they are annotated on different bases, "complete coverage" is ambiguous |
| `C-03` | MuSiQue | Hop distribution across 2/3/4 | Determines which strata are reportable (`evaluation_protocol.md` §4.2) |
| `C-04` | Both | Missing or malformed records | Count and nature; a record that cannot be parsed is not silently dropped |
| `C-05` | Both | Duplicate queries | Affects the effective sample size |
| `C-06` | Both | Test-set leakage into the corpus | Whether any gold document text appears in the question or answer |
| `C-07` | Both | Discrete coverage distribution at K=10 | The effective-sample-size input to the MDE |

### C-01 and C-07 are the two that matter most

C-01 determines the pilot's stratification, and C-07 determines whether the
experiment is powered at all. Both are cheap, both are in Week 2, and both were
discovered to be missing from the original plan — see SPEC §11 Task 7, added in
v1.1.

---

## D. Full materialisation — only after A–C pass

| ID | Check | Gate |
|---|---|---|
| `D-01` | BCP corpus downloaded and checksummed | `A-02`, `A-06` |
| `D-02` | BCP index buildable from documented steps by someone who did not write them | **Gate 2a criterion** |
| `D-03` | MuSiQue index buildable | **Gate 2b criterion** |
| `D-04` | Build time and disk measured | Feeds `docs/architecture/decision_register.md` A-03 |

`D-02`'s phrasing — *by someone who did not write them* — is SPEC Gate 2a's, and
it is the check most likely to be skipped. Substituting "the author re-ran it"
proves nothing.

---

## Per-dataset summary

| Dataset | Priority | Checks | Gate |
|---|---|---|---|
| **BrowseComp-Plus** | 1 | A-*, B-BCP-*, C-01/02/04–07, D-01/02 | **2a** |
| **MuSiQue** | 2 | A-*, B-MQ-*, C-03–07, D-03 | **2b** |
| HotpotQA | 3 | A-* only in Phase 1 | — (secondary) |
| AgenticRAGTracer | 4 | A-*, plus whether its diagnostics are reusable | — (diagnostic) |
| LongBench v2 | 5 | A-* only | — (control) |
| DeepResearch Bench | 6 | A-* only; whether FACT is per-query computable | — (deferred) |

Datasets 3–6 get metadata checks only in Phase 1. That is a deliberate scope
decision from SPEC §5.7's priority order, and the report should say so rather
than implying they were audited.

---

## Deliverables

| File | Content |
|---|---|
| `Dataset_Audit_v1.md` | Narrative per dataset, with the checks above as a checklist |
| `Dataset_Audit.csv` | Machine-readable, one row per check — see `audit_checklist.csv` for the schema |
| `Dataset_Integrity_Report.md` | Checksums, record counts, parsing failure rates |
| `Endpoint_Calibration.md` | From SPEC §11 Task 7; lives with the audit in Week 2 |

The generated reports are produced from the checks, not hand-written. SPEC §13
requires `datasets/audit/checks/` to be executable and `datasets/audit/reports/`
to be generated — a hand-written integrity report goes stale the first time a
file is re-downloaded.

## What this audit does not establish

- **That the benchmarks are good.** It establishes that they are usable and what
  their shape is. Whether BrowseComp-Plus's query-corpus construction bias
  (SPEC §5.9) undermines the conclusions is a different question, and no audit
  answers it.
- **That gold annotations are correct.** `C-01` counts them; nothing here checks
  whether they are right. SPEC §9.5 requires auditing gold annotation quality
  before adopting the coverage endpoint, and that audit is manual sampling, not a
  script.
