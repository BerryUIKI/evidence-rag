# MuSiQue audit (Gate 2b)

**Run:** 2026-12-01
**Check:** `datasets/audit/checks/musique_audit.py`
**Report:** `datasets/audit/reports/musique_audit.json`
**Scope:** MuSiQue-Ans v1.0, **both splits, every record** — dev 2,417 and train
19,938, 22,355 total. Not a sample.

---

## Result

**All four checks pass on every record in both splits.**

| Check | dev | train |
|---|---|---|
| B-MQ-01 decompositions parse | 2417/2417 | 19938/19938 |
| B-MQ-02 hop count derivable and consistent | 2417/2417 | 19938/19938 |
| B-MQ-03 support indices resolve | 2417/2417 | 19938/19938 |
| B-MQ-04 answerable flag parseable | 2417/2417 | 19938/19938 |

## Hop distribution

| Split | 2-hop | 3-hop | 4-hop | total |
|---|---|---|---|---|
| **dev** | 1,252 (51.8%) | 760 (31.4%) | 405 (16.8%) | 2,417 |
| **train** | 14,376 (72.1%) | 4,387 (22.0%) | 1,175 (5.9%) | 19,938 |

**The dev split has far more 3- and 4-hop questions than train.** 4-hop is 16.8%
of dev against 5.9% of train. Since `evaluation_protocol.md` §4.2 requires
hop-stratified reporting, and MuSiQue's value for this project is the hop
dependency, **the stratified analysis should run on dev, not train.** Train's
4-hop stratum (1,175 questions) is large in absolute terms but is a different
mixture, and pooling them would average away the difference.

## The gold unit — B-MQ-05, the question rather than the check

MuSiQue annotates **paragraphs inside a per-question paragraph list of ~20**.
Measured:

| Measure | dev | train |
|---|---|---|
| distinct supporting paragraphs per query | mean **2.65**, median 2, max 4 | mean **2.34**, median 2, max 4 |
| paragraphs listed per query | mean 20.0, median 20, min 17/16, max 20 | mean 20.0 |
| supporting paragraphs == hop count | **yes, exactly** | **yes, exactly** |

That last row is the useful one: **each hop names exactly one supporting
paragraph**, and the count of distinct supports equals the decomposition length on
every one of 22,355 records. So `gold_docids` for MuSiQue is well-defined — it is
the set of `paragraph_support_idx` in the decomposition.

**But it is not the same object as BrowseComp-Plus's gold.** BCP's gold is
documents from a 100,195-document corpus; MuSiQue's gold is paragraphs **inside a
20-paragraph list that the dataset supplies**. That has three consequences the
protocol must handle:

1. **The retrieval task is different.** In BCP, retrieval searches the whole
   corpus. In MuSiQue-Ans as distributed, the 20 paragraphs *are* the retrieval
   set — a reading-comprehension setup, not open-domain. Using MuSiQue as an
   open-domain task requires building a corpus and locating each paragraph inside
   it, which the dataset does not provide and which is real work.
2. **Paragraph → document mapping is undefined in the dataset.** A paragraph has
   a `title` and `paragraph_text` but no stable id beyond its index within the
   question. Two questions can reference the same Wikipedia article with different
   indices.
3. **Coverage is computable, but on a different denominator.** Recall over a
   2.65-paragraph gold set out of a 20-paragraph pool is not comparable to recall
   over 2.9 documents out of 100,195.

**This is Gate 2b's real finding.** The rubric asked whether the benchmark is
reproducible, and it is — perfectly. It did not ask whether it is the *same kind
of task*, and it is not. SPEC §4.3 already forbids pooling across environments;
this makes the prohibition concrete for the second benchmark.

## Two check bugs, found by the data

**1. The id prefix does encode hop count — my regex said otherwise.** First run
reported `hop_distribution_from_id: {2: 2417}` while the decomposition said
`{2: 1252, 3: 760, 4: 405}`. The regex was `^(\d+)hop$`, which only matches the
bare `2hop` form; the real prefixes are `2hop`, `3hop1`, `3hop2`, `4hop1`,
`4hop2`, `4hop3`. The decomposition was right and the id check was wrong.

After the fix the two agree exactly on all 22,355 records — which is a real
consistency result, not a tautology, because they are independent encodings.

**2. "#9 Dream" is a song title, not a hop reference.** Two train records
reference a 1970s John Lennon song whose title begins with `#9`. A regex counting
`#(\d+)` read it as a reference to a ninth decomposition step in a 2-hop question,
and reported 2 unresolvable references. Requiring the reference to be followed by
an operator (`>>`, `<`, or end of string) removes both.

Neither bug changed a pass/fail verdict, but both would have produced a wrong
number in a report. Recorded because a hop-distribution table that is silently
wrong is worse than one that is missing.

## What this establishes, and what it does not

**Establishes:**

- MuSiQue-Ans is internally consistent: decompositions parse, hop counts agree
  across two independent encodings, every supporting index resolves, every hop
  reference points at an earlier step.
- The hop distribution is known per split.
- Gold is well-defined as the set of supporting paragraph indices.

**Does not establish:**

- **That MuSiQue can serve as an open-domain retrieval benchmark.** It ships as a
  20-paragraph reading task. Building the open-domain version is separate work.
- **That the answerable flag is meaningful for the task.** All 22,355 records in
  MuSiQue-Ans have `answerable: true`; the contrast questions are in
  **MuSiQue-Full**, which was not downloaded. B-MQ-04 as written passes, but what
  it verifies is that the flag parses, not that unanswerable questions are
  identifiable — there are none here. `audit_checklist.csv` marks this
  distinction.
- **Annotation quality.** Nothing here samples whether a supporting paragraph
  actually supports its hop.

## Gate 2b status: **partial**

| Gate 2b criterion | Status |
|---|---|
| Supporting-fact decompositions parse, **with a stated validation rate** | **Met — 22,355/22,355, 100%** |
| The 2/3/4-hop distribution is reported | **Met** |
| Unanswerable contrast questions excluded from answer-EM evaluation, **and the exclusion documented** | **Not met** — MuSiQue-Ans has no unanswerable questions; MuSiQue-Full not downloaded |
| Index buildable | **Not applicable yet** — there is no corpus to index; see the gold-unit finding |

**Gate 2b cannot pass as written** until either MuSiQue-Full is audited or the
criterion is restated. The third criterion assumes a property of the benchmark
that MuSiQue-Ans does not have.

## Recommendation

1. **Download and audit MuSiQue-Full** for the unanswerable questions, or record
   that the project uses Ans only and adjust Gate 2b's third criterion. That is a
   spec change, not an audit result.
2. **Decide what MuSiQue's retrieval task is before running anything on it.** The
   open-domain version requires assembling a corpus; the reading-comprehension
   version is not comparable to BCP and must be reported separately.
3. **Use dev for hop-stratified analysis.** The distribution is what makes the
   benchmark useful, and dev has three times the 4-hop share of train.

## Reproducing

```bash
./.venv/Scripts/python.exe datasets/audit/checks/musique_audit.py
```

Takes about 90 seconds for 22,355 records. Data is not committed (26 MB for the
two splits plus a 240 MB train file); the report records the source repository
revision.
