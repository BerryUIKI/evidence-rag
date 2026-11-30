# MuSiQue-Full audit and the retrieval-task decision

**Run:** 2026-12-01
**Checks:** `datasets/audit/checks/musique_full_audit.py`, `musique_audit.py`
**Reports:** `datasets/audit/reports/musique_full_audit.json`, `musique_audit.json`

---

## Part 1 — The contrast question structure, measured

MuSiQue-Ans has **zero** unanswerable records. That made Gate 2b's third criterion
uncheckable against it. MuSiQue-Full, shipped in the same archive, does contain
them, and both labelled splits were audited in full.

| | Full dev | Full train |
|---|---|---|
| records | 4,834 | 39,876 |
| distinct ids | 2,417 | 19,938 |
| answerable | 2,417 | 19,938 |
| unanswerable | 2,417 | 19,938 |
| ids appearing **exactly twice** | 2,417 | 19,938 |
| pairs with exactly one answerable | 2,417 | 19,938 |
| pairs with **identical question text** | 2,417 | 19,938 |
| pairs with **identical answer string** | 2,417 | 19,938 |
| pairs with identical decomposition | **0** | **0** |
| decomposition failures | 0 | 0 |

### How the contrast questions actually work

Every Full record's id appears **twice**: one `answerable: true`, one
`answerable: false`, with **the same question text and the same answer string**.

The two records differ only in their paragraph list and decomposition indices,
which is why `pairs with identical decomposition` is 0 — the supporting evidence
is present in one and absent in the other.

**So a contrast question is not a question with no known answer.** It is a
question whose evidence has been withheld from the supplied paragraph list. The
answer field still names what the answer would be.

**This makes the exclusion load-bearing rather than housekeeping.** An answer-EM
metric that ignores `answerable` would score a correctly-declined unanswerable
question as **wrong**, because the reference answer is right there in the record. A
system that reliably says "I cannot determine this" would be penalised on half the
benchmark.

That is not a subtle scoring artefact — it is the difference between a benchmark
that measures whether a system knows when to abstain and one that punishes it.

### Hop distribution is identical across the pair

| | 2-hop | 3-hop | 4-hop |
|---|---|---|---|
| Full dev, answerable | 1,252 | 760 | 405 |
| Full dev, unanswerable | 1,252 | 760 | 405 |

Exactly matched, as it must be for a paired contrast. **This means the contrast
half is a free stratified control**: the same 4-hop distribution, one flag apart.

### The test split has no labels at all

`musique_full_v1.0_test.jsonl` (4,918 records) carries only `id`, `paragraphs` and
`question`. No answer, no decomposition, no `answerable`. `musique_ans_v1.0_test`
is the same.

**MuSiQue's test split cannot be used for evaluation by this project.** Answer EM
needs answers; the answerable exclusion needs the flag; the hop-stratified analysis
needs the decomposition. Any Phase 1 result must come from **dev** — which is
2,417 labelled records, not the ~5,000 the split sizes suggest.

## Part 2 — The retrieval-task decision

The question: should MuSiQue be used **open-domain** (a corpus to search) or
**reading-comprehension** (the 20 supplied paragraphs)?

Both were measured.

### What open-domain would cost

| Measure | Value |
|---|---|
| paragraph slots in Ans dev | 48,315 |
| **distinct paragraphs after dedup** | **21,100** |
| dedup ratio | 2.29× |
| extrapolated to all splits | **~105,500 paragraphs** |

Building the open-domain corpus means: deduplicating paragraphs across every
record by `(title, text)` — the dataset does not do it and supplies no stable
paragraph id — then indexing ~105K paragraphs. That is roughly the size and shape
of the BrowseComp-Plus corpus that already exists, and indexable with the same
BM25 store.

### The comparison

| | Open-domain (constructed) | Reading-comprehension (as shipped) |
|---|---|---|
| Retrieval set | ~105K paragraphs, shared | 20 paragraphs, per question |
| Comparable to BCP? | **Yes** — both are search over a shared corpus | **No** — different task |
| Retrieval metric | gold recall over the corpus | recall over a 20-item pool |
| Work to build | corpus construction + dedup + index, ~1 day | none |
| Measures gap propagation | **Yes** — a missed hop makes later evidence unreachable | **Partially** — the 20 paragraphs are usually near-miss distractors |
| Contaminates with recency | no | no |
| Distractor difficulty | whatever the corpus has | fixed at 18 distractors per question |

### Recommendation: **open-domain, constructed**

Three reasons, in order of weight.

**1. It is the only version comparable to BrowseComp-Plus.** The project's whole
design is a two-benchmark study with a shared controller and separate adapters
(SPEC §4.3), evaluated separately but on the same kind of task. A
reading-comprehension MuSiQue is a *different task* — recall over 20 items is not
recall over 100,195 — and reporting them side by side would invite exactly the
comparison SPEC §4.3 forbids.

**2. The reading-comprehension version has a structural ceiling problem.** With 18
distractors and 2.65 gold paragraphs, a strong retriever reaching all 20 documents
gets full recall trivially. The K-curve calibration would saturate immediately,
which is the problem that took BCP from the middle band to the low band only
because BCP's corpus is large. Measured on 20-item pools, this benchmark would have
**no headroom**.

**3. The work is one day and the result is reusable.** Dedup by `(title, text)`,
write ~105K rows, build an FTS5 index with the same `BM25Store`. The
deduplicated corpus also fixes a subtler problem: without dedup, the same paragraph
appears under many question-specific indices, so "retrieve this paragraph" would
have multiple valid answers and the coverage metric would be ambiguous.

### What open-domain loses

**The hop structure becomes partly invisible.** In the reading-comprehension
version, a hop's missing evidence is missing *from the supplied list*, and the
decomposition says which paragraph it would have been. In the open-domain version,
the evidence is missing because retrieval failed, which is the real question — but
it also means the "paragraph_support_idx" labels must be mapped to global corpus
ids before any hop-level analysis.

That mapping is mechanical and the audit already confirms every index resolves
(22,355/22,355), so it is a build step rather than a research question.

## Gate 2b status

| Criterion | Status |
|---|---|
| Decompositions parse, with a stated validation rate | **Met — 22,355/22,355** |
| 2/3/4-hop distribution reported | **Met** |
| Unanswerable contrast questions identifiable and excludable | **Met** — 2,417 dev / 19,938 train pairs, structure verified |
| Index buildable | **Met pending construction** — the open-domain corpus does not exist yet; ~105K paragraphs after dedup |

**Gate 2b passes as a data question.** What remains is a build, not an audit, and
it is why the third criterion is now checkable: MuSiQue-Full's pairing structure is
verified, so the exclusion rule can be written precisely.

## Recommendation to record

1. **Use MuSiQue-Full dev, not Ans.** Ans has no contrast questions, so it cannot
   support the abstention evaluation the benchmark is uniquely good for.
2. **Construct the open-domain corpus** (~105K paragraphs after dedup) so the task
   is comparable to BCP. One build step, reusing the BM25 store.
3. **Evaluate on dev only.** Test carries no labels.
4. **Do not pool with BrowseComp-Plus.** Report separately, per SPEC §4.3.
