# Hard constraints

Requirements extracted from the specification. **A violation here does not make
the system inconvenient — it makes the experiment invalid.** Ordered by how
badly the violation damages the result.

Every item names its source so that it can be re-read rather than trusted.

---

## C-1 — Budget equivalence is enforced, not intended

**Source:** SPEC §7.1, §14.4.

Compared conditions must use the same model, corpus, retriever, reranker, context
window, retrieval budget, and tool access. A condition that exceeds its cap and
still produces a record makes every comparison involving that record invalid.

**Architectural consequence:** the budget must be enforced at a point that no
condition can bypass. This is A-06.

**Already enforced in:** `configs/validate.py` (structural equality before a run).
That check is necessary and not sufficient — it verifies the configs agree, not
that the running code respects them.

## C-2 — Every evaluated query produces a valid record

**Source:** SPEC §10.3, §13.

A record conforming to `schemas/per_query_result.json` per (query, condition). Not
a log line, not an aggregate with an attached log — a record with the fields that
allow the paired analysis and the 2×2 to be computed after the fact.

**Architectural consequence:** the record writer is on the critical path for
every condition, including the trivial ones. B10 must produce the same records
as B11.

**Already enforced in:** `schemas/validate.py`.

## C-3 — Coverage and correctness are stored independently

**Source:** SPEC §9.5, §9.6.

`judgement.correct` may not be stored as a function of coverage, and coverage may
not be stored as a field derived from correctness. The 2×2 is computed at analysis
time by crossing them.

**Architectural consequence:** whatever computes the judgement must not receive
the gold-relevance of the retrieved set as an input on the path that produces
`correct`. If it does, the two are entangled and the 2×2 measures nothing.

**Already enforced in:** `schemas/per_query_result.json` — the field does not
exist.

## C-4 — B9 and No-State share one implementation

**Source:** SPEC §8.

> "No-State and B9 must share one implementation, differing by a config flag. If
> the ablation and the baseline are separate codebases, the comparison is
> confounded by implementation drift and measures two things at once."

**Architectural consequence:** this is the single most demanding constraint in
the list. It requires an agent loop in which the memory representation is
pluggable — B9 uses a scratchpad, B11 uses a structured state, and both are
strategies over the same loop. An architecture that builds B9 as its own script
and B11 as its own agent cannot satisfy this without a rewrite.

This is A-05, and it is the decision most likely to be got wrong.

## C-5 — Gate 4 requires No-State be derivable by a flag

**Source:** SPEC §12 Gate 4.

> "the definition must be specific enough that No-State can be implemented from it
> by setting a config flag"

**Architectural consequence:** the structured state must be an injectable
component, not woven through the loop. If removing the state requires editing
code, the definition was not executable and Gate 4 is failed.

C-4 and C-5 are the same requirement seen from two directions, and together they
determine the shape of the agent loop.

## C-6 — No cross-benchmark or cross-environment aggregation

**Source:** SPEC §4.3, §5.7.

Scores are reported per benchmark. There is no combined table, no average across
benchmarks, and no single headline number.

**Architectural consequence:** the results layout must key on benchmark, and no
utility may exist that averages across them. This is a guard against a
convenience function that would produce an aggregate nobody intended.

## C-7 — B0 is not a no-retrieval control on BrowseComp-Plus

**Source:** SPEC §7.2.

No context window holds 100,000 documents. A long-context comparison on BCP must
be a *retrieved-subset* control and labelled as such.

**Architectural consequence:** B0's input is per-benchmark configuration, not a
global behaviour. A single B0 implementation with one input rule is wrong.

## C-8 — No priority claim over SC-RAG

**Source:** SPEC §6.1, DECISIONS D-001.

**Architectural consequence:** none. This is a writing constraint, listed here
because it is one of the few things in this repository that is genuinely
non-negotiable, and because a future contributor reading only the architecture
document should know it exists.

## C-9 — Product behaviour is not evidence

**Source:** SPEC §14.2.

Product and research tracks may share infrastructure and have different success
criteria. Product feature completion is not evidence of academic contribution.

**Architectural consequence:** shared infrastructure is permitted and expected; a
product feature may not be used to justify a research claim. In practice this
means a product-facing path may reuse the retrieval interface, and no experiment
may report a product metric.

## C-10 — Negative results are preserved

**Source:** SPEC §14.5.

Failed configurations and unsuccessful runs are recorded, not discarded.

**Architectural consequence:** the run artefacts must be append-only in practice.
A runner that silently overwrites a failed run violates this, and it will be the
default behaviour of any runner written without the requirement in mind.

---

## What is not a constraint

Things that look like constraints and are not:

| Not required | Why it looks required |
|---|---|
| Cross-environment generalization | H4 exists in the spec but is explicitly not tested in Phase 1 |
| A local-knowledge-base adapter | SPEC §4.1 describes the environment; no Phase 1 benchmark needs it. See A-09 |
| Support for all six benchmarks | Priority 1–2 are the core; 3–6 get metadata checks only |
| Adaptive stopping that works | Whether it works is the hypothesis, not a build requirement |
| An Evidence State that is used | Ablation No-State exists precisely because this is uncertain |
