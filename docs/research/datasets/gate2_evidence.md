# Gate 2 evidence

What Gate 2a and Gate 2b each require, and which audit check produces it. SPEC §12
split the gate in v1.1 because BrowseComp-Plus and MuSiQue have very different
reproduction costs, and a single pass/fail concealed which one was actually
verified.

**A partial pass is recorded as a partial pass.** Proceeding to Gate 3 on the
strength of one benchmark when the gate asked for two is how a two-benchmark
study quietly becomes a one-benchmark study.

---

## Gate 2a — BrowseComp-Plus reproducible

SPEC §12's three criteria, restated as evidence:

| Criterion | Evidence | Produced by |
|---|---|---|
| Obfuscated fields decode cleanly | Decode procedure documented; sample of 50 queries decodes to readable text; answers and docids recovered | `B-BCP-01`, `B-BCP-02`, `B-BCP-03` |
| **Decoded identifiers map onto the corpus at 100% on a verified sample** | Every decoded docid from 20 queries found in the corpus; the verification method stated | `B-BCP-04` |
| The 2.78 GB index is buildable **by someone who did not write the steps** | Independent reproduction, with the reproducer named | `D-02` |
| Official metric vocabulary and harness in use | Config records benchmark-native metric names; harness referenced | `evaluation_protocol.md` §2, config `evaluation.metrics` |

### The 100% in criterion 2 is literal

Not "approximately", not "above 99%". A docid that does not map is a gold
document that can never be retrieved, which caps the coverage endpoint below 1.0
for that query and makes the per-query distribution wrong in a way that no later
analysis can correct.

If any docid fails to map, Gate 2a fails and the reason is recorded. The
alternatives — dropping the query, repairing the mapping — are data
modifications, and any of them requires a `DECISIONS.md` entry stating what it
invalidates.

### The independent-reproduction criterion is the one most likely to be faked

"Buildable by someone who did not write them" cannot be satisfied by the author
re-running the steps. The evidence is a second person's reproduction, and the
report should name them and the date.

In a single-person project there is no second person. In that case the honest
record is: **`D-02` not satisfied as written; substituted with a from-scratch
environment reproduction, which is weaker.** That is a legitimate way to proceed
and an illegitimate thing to report as a pass.

---

## Gate 2b — MuSiQue reproducible

| Criterion | Evidence | Produced by |
|---|---|---|
| Supporting-fact decompositions parse correctly, **with a stated validation rate** | Parse success rate over the full set; failures enumerated | `B-MQ-01` |
| The 2/3/4-hop distribution is reported | Counts, and the identification method | `B-MQ-02`, `C-03` |
| Unanswerable contrast questions are excluded from answer-EM evaluation, **and the exclusion is documented** | The exclusion rule, the count excluded, and where the filter lives | `B-MQ-04` |
| Index buildable | Reproduction | `D-03` |

### The validation rate must be a number

"Parses correctly" without a rate is an impression. The rate matters because a
decomposition that parses but produces the wrong hop count silently corrupts the
stratified analysis, which is the analysis `evaluation_protocol.md` §4.2
requires.

### The contamination risk between 2a and 2b

Both gates require an index build and both feed the same calibration run. If
Gate 2a passes and 2b fails, the Week 2 endpoint gate can still run on
BrowseComp-Plus alone — but the endpoint decision was designed around **two**
benchmarks, and the decision table's third band explicitly says "shift
hypothesis-testing weight to MuSiQue". That band is unavailable if MuSiQue is not
usable.

**Consequence:** Gate 2a passing alone is enough to run Week 2 but not enough to
run the endpoint gate in its designed form. The report must state which case
applies.

---

## What Gate 2 does not require

- **That gold annotations are correct.** The audit counts them; nothing here
  samples them. SPEC §9.5 requires a separate annotation-quality audit before the
  coverage endpoint is adopted, and that is a manual read of a sample, not a
  script.
- **That the corpus is unbiased.** SPEC §5.9's ClimbMix finding is about
  generalization, not reproducibility. A perfectly reproduced benchmark can still
  be a biased one.
- **That the four non-core datasets are audited.** They get metadata checks only
  (`audit_plan.md` priority 3–6), and the report should say so rather than
  implying full coverage.

---

## Recording the result

`Dataset_Audit_v1.md` should carry a short block per gate:

```text
Gate 2a — BrowseComp-Plus
  status:        pass | partial | fail
  criteria met:  <list of the three>
  criteria unmet:<list, with the reason>
  evidence:      <paths into datasets/audit/reports/>
  date:          <ISO-8601>
  decided by:    <name>
```

The `decided by` line matters for the same reason it does in
`endpoint_decision_gate.md`: four weeks later the question is whether the gate
was passed or assumed, and only a written decision answers it.
