# Decision Log

Decisions that change the specification, or that a future reader would otherwise have to reconstruct. Each entry records what was decided, why, and what it costs.

Format: `D-NNN — title`, then **Date**, **Status**, **Context**, **Decision**, **Consequence**.

---

## D-001 — SC-RAG is handled by containment, not by obtaining the full text

**Date:** 2026-11-30
**Status:** Active
**Affects:** §6.1, Gate 1, §11 Week 1, §11 Week 6, §15 Task 3

**Context.** SC-RAG is one of the two near-neighbour works that §6.1 identifies as decisive for ESAR's contribution boundary. The original handoff described it second-hand. Review of v1.0 flagged that the description could not be verified and that Gate 1 was therefore resting on a summary of a summary.

Three retrieval routes were then attempted and all failed:

| Route | Result |
|---|---|
| Publisher page (`sciencedirect.com/science/article/pii/S0306457325003103`) | HTTP 403 to automated access |
| DOI record `10.1016/j.ipm.2025.104369` | Resolves; abstract not exposed |
| OpenAlex and Semantic Scholar | Bibliographic metadata only; Semantic Scholar marks the paper `CLOSED` with no open-access PDF |

The bibliographic record was resolved: *"Towards evidence-aware retrieval-augmented generation via self-corrective chain-of-thought"*, Li, Ke, Liu, Wang, Liu, He, *Information Processing & Management*, 2025. No full text is reachable from this project.

**Decision.** SC-RAG is handled by containment. Specifically:

1. ESAR makes **no priority claim** over SC-RAG, explicit or implied, in any document, report, abstract, or submission.
2. The contribution rests on item 5 of §6.1 — experimentally demonstrated incremental value over strong agentic baselines — which is testable regardless of what SC-RAG does internally. Only a *novelty* claim is blocked; a novelty claim was never the plan.
3. SC-RAG is cited at title level. Its unknown cells in the comparison matrix are marked unknown; it is not characterised or contrasted mechanism-by-mechanism.
4. Gate 1 is decidable without it and no longer lists the full text as an input.
5. The one distinction that can be stated is labelled as inferred from a title: SC-RAG's named mechanism is a self-corrective **chain-of-thought** construct; ESAR's claim rests on a **state**-level construct updated and queried independently of the reasoning text.

**Consequence.** The residual risk is named rather than hidden: if SC-RAG already implements a structured evidence state with gap-driven retrieval, ESAR's novelty framing must be rewritten. That cost is an edit to an introduction, not a redesign, and it is materially lower than blocking a six-week Phase 1 on a paper nobody can open. Requiring the full text would have made Gate 1 a function of institutional access rather than of research quality.

**Reversal condition.** If the full text becomes available — institutional access, an author request, a preprint — §6.1 and the contribution boundary are revised and this entry is superseded. Nothing in Phase 1 blocks on this.

---

## D-002 — The Phase 1 implementation tree is not created in Phase 0

**Date:** 2026-11-30
**Status:** Active
**Affects:** §13, §15 Task 1

**Context.** §13 specifies an implementation tree (`datasets/`, `baselines/`, `methods/`, `experiments/`, `evaluation/`, `schemas/`, `configs/`, `logs/`, `reports/`), and §15 Task 1 creates it. The repository was initialised while the project is still in Phase 0 — specification only, no code — so the tree's creation point is a choice rather than a given.

Two options were considered: create the tree now with placeholder files, or defer it to Week 1.

**Decision.** Defer. The repository at Phase 0 contains specifications and their review trail only.

**Consequence.** Committing an empty six-level tree now would (a) assert a structure that §13 explicitly permits engineering to revise, (b) create directories that will drift before anyone fills them, and (c) put files in the repo whose only content is "this directory exists." The specification already states where the tree comes from and what it must preserve; a placeholder copy adds no information and will need to be reconciled against the spec later.

The cost is that a reader arriving at the repository sees no implementation layout. The README states this explicitly, names the tree, and points at §13 — which is more useful than an empty directory listing.

The two rules that constrain the tree's shape before it exists (§13: `methods/esar/` is README + schema only until Gate 4; `schemas/per_query_result.json` is a Week 1 deliverable) are recorded in the README so they survive the deferral.

---

## D-003 — The repository is public and Apache-2.0 licensed

**Date:** 2026-11-30
**Status:** Active
**Affects:** `LICENSE`, `NOTICE`, repository settings

**Context.** The project is a research effort whose value depends on its claims being checkable. A closed specification is checkable only by its authors.

**Decision.** `github.com/BerryUIKI/evidence-rag` is public and licensed under Apache-2.0. `LICENSE` is the unmodified canonical text; the copyright holder is declared in `NOTICE` rather than by editing the license body.

**Consequence.** Datasets are **not** covered by this license and are not committed (`.gitignore`). BrowseComp-Plus, MuSiQue, HotpotQA and the other benchmarks carry their own terms — §5.8 of the specification requires that these be verified before use, and HotpotQA's CC BY-SA 4.0 obligations in particular apply to derived material. The license on this repository covers the specification, the review documents, and any code added later; it grants nothing with respect to third-party corpora.

---

## D-004 — The per-query result schema lands ahead of the rest of the Phase 1 tree

**Date:** 2026-11-30
**Status:** Active
**Affects:** `schemas/per_query_result.json`, §10.3, §13, §15 Task 4

**Context.** D-002 deferred the Phase 1 implementation tree to Week 1, on the grounds that an empty six-level tree asserts a structure the specification permits engineering to revise. The per-query result schema is part of that tree (`schemas/`) and could have been deferred with it.

It was not, because it is unlike the rest of the tree in one decisive respect: it is the only artifact whose late arrival cannot be repaired. A directory created in Week 4 costs nothing. A log format invented separately by five baselines in Week 4 means Week 5's paired comparisons require re-running every baseline, because §10's paired analyses and §9.6's 2×2 table need records that join across conditions on a shared shape.

**Decision.** `schemas/per_query_result.json` is written now, validated by `schemas/validate.py`, and treated as frozen for Phase 1. Records are produced by every condition from B0 onward. Schema changes during Phase 1 require a version bump of `schema_version` and a `DECISIONS.md` entry stating which analyses the bump invalidates.

**Consequence.** The repository now contains one directory from the deferred tree, which is a deliberate exception rather than the start of filling it in. The README states this so a reader does not infer that the tree has been created.

The schema deliberately stores raw observations and derives every metric at analysis time — no `gold_recall`, no coverage field, no combined correctness-and-coverage. The reason is that the primary endpoint itself is not yet chosen (it is decided in Week 2 by the headroom calibration), so a derived field written today would encode an assumption that is scheduled to be tested. This is also why `extensions` exists as a free-form escape hatch: new evidence-state and gap metrics will be added during Phase 2, and they should not require a core-schema change.

**Not covered by this decision.** `configs/schema.json` remains deferred with the rest of the tree. It is the other Week 1 artifact that §14.1 implies, and it is tracked in `schemas/README.md`.

---

## D-005 — The experiment config schema lands with the per-query schema

**Date:** 2026-11-30
**Status:** Active
**Affects:** `configs/schema.json`, `configs/validate.py`, §7.1, §14.1

**Context.** §14.1 lists eight categories of metadata every experiment must record. §7.1 lists six properties that must be *equivalent* across compared methods. Both were prose. Prose requirements of this kind fail in a predictable way: not by being ignored, but by being satisfied differently by five people, none of whom can tell afterwards which of them deviated.

**Decision.** `configs/schema.json` makes the §14.1 categories required fields. `configs/validate.py` additionally checks §7.1 across each `comparison_family`, treating an undeclared difference in model, corpus, retriever, reranker, budget cap, source-metadata access or evaluation config as a failure rather than a warning.

Two fields are deliberately excluded from the equality set, for opposite reasons:

- `prompt.version` — B9 and ESAR differ in prompt by construction. That difference is the intervention.
- `tools.available` — compared pairwise instead, because the tool set is where the intervention lives (B10 adds a blacklist, B11 adds a state) while §7.1 still requires that no *capability* be withheld. A difference outside the three declared interventions is reported as unfair.

**Consequence.** Writing the configs surfaced two errors in the example set that no amount of re-reading the specification had surfaced:

1. B9 had been given a smaller retrieval action space than ESAR (`search` and `rewrite_query` only, versus four more). §7.1.1 requires the same tools; with a narrower action space the comparison would have measured tool access as well as structure. B9 now holds the full action space and lacks only the structured state.
2. B3 had been placed in the same family as the agents. It is single-round and they are multi-round, so `budget.max_rounds` flagged it. B3 now sits in `bcp-reference` and is reported as a reference point, not as a hypothesis test.

Both were caught by the machine check and by nothing else. That is the argument for the check.

**Known limitation, stated rather than hidden.** `extensions` is not read by the equivalence checker, so a confound placed there would not be caught. The rule that nothing in the core schema may move into `extensions` is therefore a convention backed by review, not by the validator.

---

## D-006 — Research planning lives under `docs/research/`, not `research/`

**Date:** 2026-11-30
**Status:** Active
**Affects:** SPEC §13 directory tree

**Context.** SPEC §13 specifies a top-level `research/` tree with
`literature/`, `problem_definition/` and `publication/` beneath it. The
repository already carries `docs/spec/` and `docs/reviews/`, so following §13
literally would produce two parallel document hierarchies at the top level.

**Decision.** Research planning lives at `docs/research/`, with `literature/`,
`problem_definition/`, `specification/`, `datasets/` and `publication/` beneath
it. `docs/` is now the single place a reader looks for prose.

**Consequence.** A deviation from §13, recorded here rather than silently
applied. SPEC §13 permits engineering to "adjust the implementation structure
when justified"; this is the justification, and the spec itself is not amended
because it is a frozen handoff document.

One new directory has no §13 counterpart: `docs/research/specification/`. §11
Week 3 names four deliverables that belong together (`Research_Task_Spec`,
`Evidence_State_Schema`, `Retrieval_Action_Spec`, `Evaluation_Protocol`) but
§13 assigns them no home. `specification/` is that home.

The code tree (`baselines/`, `methods/`, `experiments/`, `evaluation/`,
`datasets/` as data directories) remains deferred per D-002.

---

## D-007 — The evidence state schema is v0 and provisional, not v1

**Date:** 2026-11-30
**Status:** Active
**Affects:** `docs/research/specification/evidence_state_schema_v0.json`, SPEC §11 Week 3

**Context.** SPEC §11 Week 3 names the deliverable
`Evidence_State_Schema_v1.json`, and SPEC §14.3 says not to optimise the data
model around assumptions that have not been validated. Those two instructions
conflict when the schema is written before any experiment.

**Decision.** The schema ships as `evidence_state_schema_v0.json` with
`x-status: provisional`, `x-revisable-after: literature review and pilot
experiments`, and a list of named revisit triggers. It is executable and
validated; it is not v1.

**Consequence.** A file called v1 that has never been tested is a v1 in name
only, and the name invites exactly the premature commitment §14.3 forbids. The
file is `v0` until the literature review either confirms it or changes it.

Two known defects are recorded in the file itself rather than fixed, because
fixing them now would imply a confidence the project does not have:

- `source_coverage` should be `self_assessed_coverage` (D-007's own naming
  hazard, documented in `terminology.md`). The rename is queued for v1 and must
  happen before any implementation reads the field.
- `retrieval_history[].new_docids` is a stored derivation, which violates the
  schema's own no-derived-values rule. It is kept for the marginal-value stopping
  rule and must carry a runtime invariant (INV in `docs/architecture/invariants.md`).

---

## D-008 — Tool names in the config enum are the action names

**Date:** 2026-11-30
**Status:** Active
**Affects:** `configs/schema.json`, all `configs/examples/*.json`

**Context.** While writing `docs/research/specification/retrieval_action_spec.md`,
a mechanical cross-check found that `configs/schema.json` used
`independent_source_search` and `contradiction_investigation` for what the action
spec calls `independent_source` and `investigate_contradiction`. Two names for
one concept, in a repository whose config validator compares tool sets for
fairness.

**Decision.** The five selecting actions use exactly the names of
`per_query_result.json` `action_type`. `configs/schema.json` also holds five
capabilities that are not actions (`search`, `scratchpad`,
`structured_evidence_state`, `dedup_blacklist`, `source_metadata`), and
deliberately does **not** hold the two non-selecting actions (`single_round`,
`fixed_round`), which are baseline behaviours rather than selectable
capabilities.

**Consequence.** A second real error surfaced in the same pass: every agent
config was missing `retrieve_subquestion`, the action that gap-driven selection
most obviously requires. It was absent from B9, B10 and B11 alike — so the
fairness check passed, because all three were wrong in the same way.

That is worth recording on its own: **an equality check cannot detect an error
present in every member of a family.** It caught B9's narrower tool set because
that was asymmetric. It could not catch a missing action that all conditions
lacked. Symmetry is not correctness, and the human review of the action list is
what caught this one.

---

## D-009 — Architecture review outcome: ten ADRs

**Date:** 2026-11-30
**Status:** Active
**Affects:** all future implementation

**Context.** The architecture brief in `docs/architecture/` listed ten decisions
and eight open questions and deliberately named no preferences. The review has
now been conducted; its record is `docs/architecture/review.md` and its outcomes
are ADR-001 … ADR-010 in `docs/architecture/adr/`.

**Decisions, in brief:**

| ID | Decision |
|---|---|
| A-01 | One package, four layers (`core`, `adapters`, `evaluation`, `runner`), layering enforced by an import test rather than by packaging |
| A-02 | Retriever returns scored docids; text comes from a separate document store; reranking is not a retrieval call |
| A-03 | Documents in SQLite, BM25 via FTS5 (already compiled in), document-level granularity; dense retrieval conditional on resolving torch |
| A-04 | Thin Anthropic client with a content-addressed cache keyed on model version + prompt + params + tool set |
| A-05 | One loop; memory is a narrow `render()` strategy; capabilities are a declared set that generates the tool list |
| A-06 | Budget checked in the loop, asserted in the retriever, verified from the record |
| A-07 | Three stages: run (correctness null) → judge (cached by record+judge) → analyse (coverage computed, never stored) |
| A-08 | Append-only JSONL, resumable by key, one writer per file |
| A-09 | External environment only in Phase 1; the interface stays environment-agnostic |
| A-10 | Repeats adopted for agent conditions; aggregation by mean with variance reported |

**Consequences that touch existing artefacts.**

1. **`schemas/per_query_result.json` bumped 1.0.0 → 1.1.0**, adding a required
   `repeat_index`. ADR-010 concluded that agent conditions are non-deterministic
   even at fixed settings and adopted three repeats at $2,171 for a full run. A
   record is therefore no longer unique per (query, condition). Example records
   and the invalid fixture were updated.
2. **`invariants.md` INV-13 amended to INV-13′.** The old form was explicitly
   unsatisfiable once repeats were adopted, and said so.
3. **`configs/schema.json` gained `execution.repeats`**, and
   `configs/validate.py` now includes it in the equality check — repeats are part
   of what makes a comparison fair, not an implementation detail.
4. **Model ids in the example configs corrected** to `claude-opus-5-5`. The
   previous `claude-opus-5` with a date suffix was both a different model and a
   higher price ($5/$25 vs $4/$20); the cost model in `review.md` is computed on
   the corrected one. Sampling params were replaced with `effort: medium`,
   because temperature is rejected on Opus 5.5.

**The largest finding is not in the register.** Dense retrieval (B2) needs an
embedding model, which needs `torch`, which is not installed and has no
guaranteed wheel on Python 3.14 — and this machine has no other Python. B2 is a
prerequisite for B3, B4, B5 and every agent condition, so this is a Gate 3a
risk discovered at review time. ADR-003 sets out three escalating options and
records the deviation that applies if all fail. **The first task of Week 1
implementation is to attempt the install**, because it costs five minutes and
decides whether B2 exists.

---

## D-010 — Research design now lives in `docs/research/`, code does not exist yet

*(Superseded by D-006 for the directory question; this entry records only the
verification state at the end of planning.)*

**Date:** 2026-11-30
**Status:** Informational

**State at the end of Phase 0:**

- Specification: v1.1, frozen.
- Research planning: complete to the extent possible without reading papers or
  touching data. `docs/research/README.md` maps every spec deliverable to a path
  and a status.
- Architecture: decided (D-009).
- Code: **none**.
- Datasets: **not downloaded**.

**What is genuinely missing, as opposed to merely unstarted:** five paper
reviews are skeletons whose notes say so; TACER's body has not been read and it
carries the single question that decides the contribution boundary; no dataset
check has been run; the evidence state schema is v0 and provisional.

None of those can be produced by writing more documents. They require reading,
installing, and measuring — which is what Phase 1 is.

---

## D-011 — `torch` installs on Python 3.14; dense retrieval is viable, with a caveat that changes ADR-003

**Date:** 2026-11-30
**Status:** Active
**Affects:** ADR-003, Gate 3a, the Week 2 calibration

**Context.** ADR-003 identified the largest risk in the architecture review:
dense retrieval (B2) needs an embedding model, which needs `torch`, which was not
installed on Python 3.14.8 — the only interpreter on this machine. B2 is a
prerequisite for B3, B4, B5 and every agent condition.

**Result: it installs.** `torch 2.15.0` has a `cp314-cp314-win_amd64` wheel
(130 MB). The full stack went in without a compile step:

```
torch                2.15.0+cpu
sentence-transformers 6.3.0
transformers          5.24.1
numpy                 2.5.5
```

An end-to-end test — load `all-MiniLM-L6-v2`, encode documents, check the output —
runs: 384-dim embeddings, unit norm, no error.

**ADR-003's branch 2 (install a second Python) and branch 3 (record B2 as a
deviation) are not needed.** B2 exists.

### What the test also found, which matters more than the install

**The wheel is CPU-only.** `torch.version.cuda` is `None`; `torch.cuda.is_available()`
is `False`. The RTX 4060 Ti is not used by this build. That is fine for the
retrieval workload — see the throughput below — but it should not be assumed when
planning the Week 2 calibration.

**Embedding throughput, measured on this machine:**

| Workload | Throughput | 100,195 docs |
|---|---|---|
| 300-word docs | 40.6 docs/s | **41 min** |
| 800-word docs | 43.4 docs/s | **39 min** |

One-off index build cost of about 40 minutes. Acceptable, and it does not need to
be repeated unless the model or the preprocessing changes.

**The caveat that changes the index design.** `all-MiniLM-L6-v2` has
`max_seq_length = 256` **tokens**. A 300-word document is ~302 tokens before any
truncation — so the default model silently discards most of every real document.
The measured throughput is real, but it is throughput for encoding
roughly one-third of each document.

For dense retrieval this may be acceptable (the head is often the most topical
part), but it must be a **deliberate choice recorded in the retriever config**, not
a default that nobody noticed. Options, in order of preference:

1. Use a longer-context embedding model (512 or 8192 tokens) — more expensive to
   encode, correct coverage.
2. Chunk documents to ≤256 tokens and store multiple vectors per docid, then
   max-pool to document level for the coverage metric. This conflicts with
   ADR-003's document-level decision and would need revisiting.
3. Accept head-only truncation and record it in
   `configs/schemas retriever.config_hash` provenance with a note.

**Decision: option 3 for the Week 2 calibration, option 1 before any reported
result.** The calibration only needs to know whether headroom exists; the
reported numbers need an embedding that actually reads the document. This is
recorded rather than left implicit because it is exactly the kind of default that
produces a published claim about documents the model never read.

---

## D-012 — TACER read in full: the boundary is stronger than v1 stated

**Date:** 2026-11-30
**Status:** Active
**Affects:** `contribution_boundary.md` §2.1, `research_gap_matrix.md`, Gate 1

**Context.** `notes/tacer.md` §7 flagged one question as the most load-bearing
unverified claim in the literature set: does TACER issue a new retrieval query?
If it did, the contribution boundary collapsed to the action space alone.

The full text was obtained from the ACL Anthology PDF and read end to end,
including the appendix rules and the limitations section.

**Answer: TACER issues exactly one retrieval per query.** §3.1: "All methods in a
retrieval condition share the same candidate list; only the context policy
changes." §7: TACER "cannot recover evidence that retrieval never found."

**Consequence — the boundary is rewritten, and it gets stronger, not weaker.**

The previous draft led with "the difference is timing and action space, not
signal" and treated evidence-introduction as implied. That buried the strongest
claim under two weaker ones. The new lead is:

> TACER cannot introduce evidence that retrieval did not return. ESAR can.

That is checkable against the paper's own limitations section in one paragraph,
whereas the timing claim needs §3.1. Leading with the verifiable statement is the
right ordering and it was not available before the text was read.

**A new gap in the baseline set, recorded.** TACER's answer to a retrieval miss is
"use a stronger retriever, then apply us." ESAR's practical competitor is
therefore *strong retriever + context controller*, and the baseline set controls
for structure (B9 versus B11) but **not** for that. Phase 1 does not test ESAR
against the composite strategy a practitioner would actually deploy.

This is not a flaw that invalidates Phase 1 — the structure question is real and
B9 answers it — but it is a limitation the gate report must state rather than
leave for a reviewer to find. At Week 3, when the baseline set is finalised,
either add a B3+TACER-style condition or record why not.

**Also reusable from TACER, recorded because it is cheap:** the fallback-risk rule
table (its Table 13) is a concrete published rule set for "the answer looks
unsupported", and its token accounting includes the failed first pass. ESAR's
`budget.input_tokens` should do the same, which ADR-006 already requires.

---

## D-013 — IRCoT read in full: the endpoint has a precedent, and the stop signal is the sharpest gap

**Date:** 2026-11-30
**Status:** Active
**Affects:** `evaluation_protocol.md` §2.1, `contribution_boundary.md` §2.3,
`research_gap_matrix.md`

**Context.** IRCoT (B5) is one of the two closest baselines. Its full text was
read from the ACL PDF, including §3 (method), §4 (setup), the metric footnotes,
and Limitations.

### Finding 1 — the stop signal is worse than expected, and that helps the motivation

IRCoT terminates when the generated CoT contains the string `"answer is"`, or at
8 steps (§3.1). The first is a **fluency signal**, not an evidence signal: the
model stops because it wrote the phrase, not because the evidence supports a
conclusion.

That is a sharper statement of why a Stopping Policy is needed than the abstract's
version, and it should replace it in any motivation section. It is checkable from
the baseline's own method description.

### Finding 2 — the primary endpoint has a published precedent and should cite it

IRCoT rejects Recall@k / Precision@k because "the total number of reasoning steps
varies for questions … the total number of retrieved paragraphs also varies …
This makes Recall@k, Precision@k, etc., also not applicable as metrics for any
given k", and instead caps every system at 15 paragraphs and measures gold recall
within what was retrieved (§4 footnote 7).

**That is `gold_relative_coverage`, proposed in this repository as though it were
a design choice.** It is not. `evaluation_protocol.md` §2.1 now cites it.

The distinction matters for the quality of the argument: the existing rationale in
`endpoint_decision_gate.md` is that a per-k metric has no *headroom* on a
saturated baseline. The stronger and prior reason is that a per-k metric is
**undefined** when conditions retrieve different amounts — and they do by
construction, since that is the whole point of an adaptive policy.

### Finding 3 — the fixed action rule is the reason B5 is not the decisive control

IRCoT's next query *is* the last CoT sentence. The content varies with the
reasoning, but the mapping from state to action never does, because there is one
action and no selection. ESAR's claim is about the mapping, so a baseline with no
mapping cannot test it.

That is a scope statement about IRCoT, not a criticism: the paper asked whether
interleaving works, and it does — up to 21 retrieval points and 15 QA points over
one-step retrieval. It did not ask whether the decision rule matters.

### Finding 4 — the authors name this project's problem as future work

From IRCoT's Limitations: "Future work can focus on, for instance, dynamically
deciding when to retrieve more information and when to perform additional
reasoning with the current information."

Combined with TACER's authors independently flagging the same gap from the context
side, the problem has two acknowledgements from the two nearest neighbours. That
strengthens §2.2's motivation and says nothing about whether ESAR solves it. The
distinction must survive into any draft.

### Consequence

`contribution_boundary.md` §2.3 expanded from a paragraph to a section covering
all three differing axes. `evaluation_protocol.md` §2.1 gained the IRCoT citation
and the corrected argument ordering.

---

## D-014 — B6 (Self-RAG) is dropped from Phase 1 because it cannot be run fairly

**Date:** 2026-11-30
**Status:** Active
**Affects:** SPEC §7 baseline table, `configs/README.md`, the pilot comparison set

**Context.** Self-RAG was read in full. SPEC §7 had flagged that it "may require a
specially trained model" and required its differences to be documented. The text
makes the problem concrete:

| Requirement | Status here |
|---|---|
| Fine-tune a 7B model, 3 epochs, batch 128, on 4×A100 80GB (Appendix B.1) | Not available |
| Reflection-token probabilities at inference | Not exposed by the Claude API; the paper states ChatGPT and GPT-4 could not support it either (Appendix A.2) |
| A matched base model for a controlled comparison (SPEC §7.1) | The released checkpoints are Llama2-7B/13B — a different model from every other condition |

**Decision. B6 is dropped from Phase 1.** No config, no run, no entry in the
comparison tables.

**Why dropping is better than the alternatives:**

- **Using the released checkpoint** would compare ESAR-on-Claude against
  Self-RAG-on-Llama2. That is a comparison of models, and SPEC §7.1 exists
  precisely to forbid it. It would also require local 7B inference on a machine
  whose only accelerator is an unusable-for-torch CPU build (D-011).
- **Reimplementing the reflection tokens as prompted judgements over Claude**
  would not be Self-RAG. It would be a prompt-engineered approximation with a
  different mechanism and no training. Reporting it under B6 is exactly the
  attribution error SPEC §14.4 forbids, in the opposite direction: presenting a
  weaker method as a fair baseline.
- **Deferring to Phase 2** is honest but changes nothing about Phase 1.

**What dropping costs.** A reference point, and nothing else. No hypothesis
depends on B6. The decisive comparison is B9/B10, and B5 already covers iterative
retrieval with a published baseline that runs on the same model as everything else.

**What the reading contributed even though B6 is dropped.**

Self-RAG turned out to answer a different question from ESAR, and the gap matrix
gained its first `n/a` because of it: Self-RAG decides *whether* to retrieve, not
*what* to retrieve next, and has no multi-round retrieval for a stopping policy to
terminate. Recording that as `no` would have implied it tried and failed at
something it never attempted. That distinction is in the matrix legend now.

The three completed rows together show the contribution's shape more clearly than
any of them alone:

| Neighbour | Rounds | Introduces evidence | Accumulates state | Stops on a signal |
|---|---|---|---|---|
| TACER | 0 | no | no | n/a |
| IRCoT | up to 8 | yes | text chain only | no (fluency) |
| Self-RAG | n/a | yes, once | no | n/a |
| **ESAR** | multi | yes | **yes** | **yes** |

No neighbour has all four. That statement needs no claim about novelty — it is a
description of the matrix as it stands.

---

## D-015 — GraphRAG resolves the "structured representation" ambiguity as a false overlap

**Date:** 2026-11-30
**Status:** Active
**Affects:** `contribution_boundary.md` §2.5, `research_gap_matrix.md`, Gate 1

**Context.** SPEC §6's related-work table gives GraphRAG the relevance phrase
"structured evidence representation" — the only phrase in that table that could
plausibly describe ESAR. That made it the related-work entry most likely to be
mistaken for a prior version of the same idea, and the boundary document had been
asserting the difference without a source.

GraphRAG was read in full (arXiv 2404.16130v2).

**Finding: the overlap is lexical, not mechanistic.**

GraphRAG builds a corpus-level entity/relation/claim graph **offline**, partitions
it with hierarchical Leiden community detection, pre-generates a summary per
community, and answers a query by map-reducing those summaries (§3.1). Nothing is
conditioned on the query until that final step; nothing accumulates during a task.

ESAR's state represents the **search** — what has been established, what has not,
what budget remains. GraphRAG's graph represents the **corpus** — what the
documents contain. Different objects, built at different times, used for different
decisions.

**And they target different tasks by design.** GraphRAG's question-generation
algorithm requires questions that "require understanding of the entire corpus" and
that "**do not require retrieval of specific low-level facts**" (§3.2, Algorithm
1). It is built for global sensemaking and explicitly not for the fact-seeking
questions BrowseComp-Plus and MuSiQue contain.

**Consequence.** `contribution_boundary.md` §2.5 changed from an assertion
("structured representation is not the contribution") to a table plus a citation.
The matrix's GraphRAG row is mostly `n/a` rather than `no`, because GraphRAG does
not make per-query retrieval decisions — recording `no` would imply it tried and
failed at something it never attempted.

**Gate 1 status.** With GraphRAG read, all four works SPEC §6.1 identifies as
decisive for the boundary have been read in full: TACER, IRCoT, Self-RAG,
GraphRAG. The evidence is collected in `docs/research/literature/gate1_evidence.md`
and is ready for review. Gate 1 is not declared passed here — that is a review
decision.

---

## D-016 — Literature review rewritten as v2, with a prediction audit

**Date:** 2026-11-30
**Status:** Active
**Affects:** `docs/research/literature/literature_review.md`, `docs/research/README.md`

**Context.** v1 of the literature review was written when the gap matrix was
almost entirely `unread`. Its arguments were conditional: "if TACER issues new
queries, the timing axis collapses"; "if Self-RAG's critique operates on task-level
gaps, the Stopping Policy loses distinctiveness". Those were good conditional
statements, and once the four papers were read they became stale — the conditions
had been resolved and the prose still spoke as though they had not.

**Decision. v2 replaces v1 in place.** No v1 archive is kept because v1's content
was entirely forward-looking; there is no finding in it that the new version
drops. Its three predictions are carried into v2's §5 and checked there, which is
better than preserving the original text.

**§5 is the part worth keeping.** v2 records what v1 predicted against what the
papers actually said:

| v1 predicted | Outcome |
|---|---|
| TACER issues new queries → timing axis collapses | Did not |
| Self-RAG's critique is task-level → Stopping Policy loses distinctiveness | Did not |
| Some method shows gap detection plus retrieval planning → contribution narrows | None does |

**All three predictions of narrowing were wrong, and all three were wrong in the
project's favour.** That pattern is exactly what should make a reader distrust a
review, so v2 states it explicitly and then defends the readings: each conclusion
is quoted from the paper's own method or limitations section, and each is recorded
in a note with a section number, so any of them can be checked in minutes.

A review that only reports the conclusions it reached is unauditable. A review that
reports its failed predictions is at least falsifiable.

**What v2 adds beyond v1:**

- §2 describes what each of the four neighbours actually does, not what the matrix
  cell says — the table compresses away the reason, and the reason is where the
  boundary lives.
- §4 states the matrix's argument plainly and then names the caveat: the last two
  columns are not independent of the first, because a system with no multi-round
  retrieval has no stopping question. The matrix's value is in columns two and
  three, where all four neighbours have real, differing values.
- §6 records the two findings that changed the plan rather than the boundary
  (B6 dropped, endpoint precedent).

**What v2 does not do.** It does not claim Gate 1 is passed. That is a review
decision, and `gate1_evidence.md` exists so that decision can be made against
evidence rather than against prose.

---

## D-017 — BrowseComp-Plus decodes cleanly; three findings change the Week 2 plan

**Date:** 2026-11-30
**Status:** Active
**Affects:** `evaluation_protocol.md` §2.2, `endpoint_decision_gate.md`,
`datasets/audit/reports/BCP_Decode_Report.md`

**Context.** Gate 2a's first criterion is that BrowseComp-Plus's obfuscated fields
decode cleanly, and nothing downstream is possible until they do. One shard
(`test-00005-of-00006.parquet`, 138 records — the whole shard, not a sample) was
downloaded and checked end to end.

**Result: all five decodability checks pass, 138/138.** The scheme is the
benchmark's own, reimplemented from
`texttron/BrowseComp-Plus:scripts_build_index/decrypt_dataset.py`: base64, then XOR
against a repeating SHA-256 key derived from the canary string.

**Gate 2a is partial, not passed.** Two criteria remain and both are the expensive
ones: decoded docids mapping onto the corpus (needs the 2.78 GB download) and an
independent index build. The credential-critical risk — can this dataset be read at
all — is settled.

### Finding 1 — gold counts are far more skewed than "≈2.9 average" implies

The spec quotes an average of 2.9 gold documents per query. The measured
distribution over 138 records:

| gold docs | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| queries | 50 | 28 | 28 | 12 | 9 | 4 | 5 | 1 | 1 |

**36% of queries have exactly one gold document.** On a single-gold query,
coverage is binary — 0 or 1, nothing between. That compresses the effective sample
size further than `endpoint_decision_gate.md` assumed, and it makes the middle
decision band (budget-to-full-coverage) the likely outcome rather than the
pessimistic one: a metric with only two values per query has almost no power as a
mean, but "was the whole set retrieved within N calls" is a well-behaved indicator.

**Consequence:** `endpoint_decision_gate.md`'s measurement should report the
gold-count distribution alongside the recall curve, and the band decision should
weight the fraction of single-gold queries, not only the mean recall.

### Finding 2 — `gold_docs` is a strict subset of `evidence_docs`

Overlap is 1.0 on every record. This was not stated anywhere in the specification,
and it makes "complete coverage" ambiguous in a way that matters: complete *gold*
coverage and complete *evidence* coverage are different targets, the second
strictly harder.

`schemas/per_query_result.json` already stores the two fields separately, so no
schema change was needed. `evaluation_protocol.md` §2.2 now says **gold** explicitly
and forbids paraphrasing the metric as "complete evidence coverage".

### Finding 3 — the first version of check B-BCP-04 was wrong, and the data showed it

The check unioned the three doc lists and failed all 138 records with 2–4
"duplicates" each. The duplicates were gold documents reappearing in
`evidence_docs` — the intended design. The check now tests uniqueness within each
list, and finding 2 came out of investigating the failure.

**This is the argument for running checks against real data rather than reasoning
about them.** A plausibility argument for "docids should be unique within a record"
would have passed review and been wrong.

---

## D-018 — A gitignore pattern had been silently hiding the dataset audit docs

**Date:** 2026-11-30
**Status:** **Fixed** — this entry records a defect found and closed in the same commit
**Affects:** `.gitignore`, `docs/research/datasets/` (4 files that had never been committed)

**Context.** While staging the BrowseComp-Plus audit, `git status` showed fewer
files than expected. Investigation found that `docs/research/datasets/` — the audit
plan, licence matrix, checklist and Gate 2 evidence — had **never been committed**,
across three commits that appeared to include them.

**Cause.** `.gitignore` line 18 was `datasets/`. Without a leading slash, git treats
that as matching a directory named `datasets` **at any depth**, so it silently
ignored `docs/research/datasets/` as well as the intended top-level `/datasets/`.
`git add -A` respected the ignore and reported nothing.

**Why it went unnoticed.** Every commit message in this repository names the files
it touched, and the audit documents had not been named in any of them, so there was
no contradiction to notice. Nothing failed; the files simply were not there.

**Fix.** The pattern is now `/datasets/`, anchored to the repository root. The
negation rules for the tracked audit tree are unchanged and still work.

**How it was caught.** Not by review and not by any check — by counting:
`git ls-files docs/research/` returned 28 while `find docs/research -type f`
returned 32. A discrepancy between what the repository believes it contains and
what is on disk is the only reliable detector for this class of failure, and it is
worth running after any change to ignore rules.

**Recorded rather than quietly fixed** because the failure mode generalises: a
too-broad ignore pattern produces no error, no warning, and no failing test. It
produces a repository that is missing files everyone believes are committed.

---

## D-019 — Docid mapping verified at 100%, and the corpus side is plaintext

**Date:** 2026-11-30
**Status:** Active
**Affects:** Gate 2a, the Week 2 K-curve calibration, ADR-003

**Context.** SPEC Gate 2a's second criterion is that decoded identifiers map onto
the corpus at 100% on a verified sample. `bcp_decode.py` (D-017) had only checked
uniqueness within a record; the mapping needs the corpus.

**The full corpus was downloaded** — 7 shards, 1.76 GB compressed — and all
100,195 documents read. Against the 138 query records of one test shard:

| List | Checked | Found | Coverage |
|---|---|---|---|
| `gold_docs` | 359 | 359 | 1.000000 |
| `evidence_docs` | 894 | 894 | 1.000000 |
| `negative_docs` | 10,624 | 10,624 | 1.000000 |

11,877 of 11,877. Zero missing. 138 of 138 queries have complete gold and complete
evidence present. No duplicate docids across the seven shards.

**The corpus document count matches SPEC §5.1 exactly: 100,195.**

### Finding — corpus-side docids are plaintext

Only the query-side fields are obfuscated. The corpus's `docid`, `text` and `url`
need no decoding. This is stated nowhere in the specification or the dataset card.

Three consequences:

1. **The index build needs no decode step** — only query-side decoding, which is
   one pass over 830 records rather than one over 100,195.
2. **Gold docid comparison is a plain string comparison** against the corpus, not a
   decode-then-compare on both sides.
3. It explains the shape of decoded docids: small integers as strings (`97206`),
   not the base64-looking tokens seen in the obfuscated fields.

This is recorded because it is a fact about the dataset that changes how the
retrieval adapter is written, and it was not discoverable from the documentation.

### What this unblocks

Three things were conditional on the mapping being correct, and now are not: the
Week 2 K-curve calibration, the index build, and the well-definedness of the
coverage metric itself. A single missing docid would have capped that query's
coverage below 1.0 in a way no later analysis could repair.

### A corpus manifest is committed

`datasets/audit/reports/bcp_corpus_manifest.json` records the per-file sha256 and
the dataset revision (`b27b02bc…`). The corpus itself is not committed — 1.76 GB
and licensed — so the manifest is how a later reader confirms they have the same
bytes this audit ran against.

### Gate 2a status

Three of four criteria met. The remaining one — the index buildable by someone who
did not write the steps — is procedural rather than technical. `gate2_evidence.md`
already records how to handle it honestly in a single-person project.

---

## D-020 — BM25 index built; calibration run exposed two query-construction bugs and one unfinishable comparison

**Date:** 2026-12-01
**Status:** Active (calibration incomplete — B3 pending the dense index)
**Affects:** `evidence_rag/adapters/bm25_store.py`, `experiments/calibration/`, the
Week 2 endpoint gate

**Context.** ADR-003 chose SQLite + FTS5 for BM25. The index was built over the
full corpus: **100,195 documents in 498 s (8.3 min), 4.4 GB on disk.**

A single-document sanity check passed: the query `"Stephen Fontenot music
neuroscience grant"` returned `97206` as the top hit, which is the gold document
for the first probe query. That check is why the subsequent failure was caught
quickly rather than reported as a result.

### Bug 1 — implicit AND made recall exactly zero

The first query construction joined quoted tokens with spaces, which FTS5 reads as
AND. BrowseComp-Plus queries are 200–400 token reconstructions of a riddle; no
document contains all of them. The smoke run returned **0.0000 mean recall on all
30 queries**.

A zero that uniform is a bug, not a finding, and it was caught only because the
smoke test was 30 queries with per-query output rather than an aggregate.

### Bug 2 — naive OR made queries take 90 seconds

Joining with `OR` fixed recall and produced a worse failure: the first eight common
tokens of a query ("In", "2022", "an", "article", "was", "published", "by", "a")
match **99,296 of 100,195 documents**, so `bm25()` had to score nearly the whole
corpus. Measured: **90–100 s per query**, which makes an 830-query calibration
take 21 hours.

Fix: stopword removal plus a cap on content terms, longest first. **1.1 s per
query**, a ~80× improvement, with the candidate set cut by more than an order of
magnitude.

Both failures are recorded because neither is visible in an aggregate metric and
both would have poisoned everything downstream: the first as a silently impossible
result, the second as a run that never finishes.

### Result so far — BM25 only, and why it does not answer the gate

All 138 queries, B1 only:

| K | mean recall | fraction at 1.0 | fraction at 0.0 |
|---|---|---|---|
| 5 | 0.0459 | 0.02 | 0.91 |
| 10 | 0.0594 | 0.04 | 0.89 |
| 20 | 0.0643 | 0.04 | 0.88 |
| 50 | 0.0970 | 0.06 | 0.83 |
| 100 | 0.1447 | 0.09 | 0.77 |

**This does not select the endpoint.** The gate in
`endpoint_decision_gate.md` is defined on **B3, the strong baseline** — the whole
point is to ask whether a *strong* retriever already saturates the endpoint. BM25
at 0.059 says the opposite of saturation and says nothing about B3.

Reporting 0.059 as a gate result would produce the "low" band and the
`gold_relative_coverage` endpoint, and would be **wrong in the direction that
wastes the experiment**: a low-band selection assumes headroom exists, when what
BM25's number actually shows is that a weak retriever retrieves nothing.

### Why the low BM25 numbers are nonetheless informative

Spot inspection of the first query's gold documents shows why:

- The query describes "a person who holds a doctoral degree" whose "two passions
  could coincide to help a minor".
- The gold document is titled "Sound Science: Researcher Investigates How Music
  Alters the Mind" and names **Dr. Yune S. Lee**.

There is almost no lexical overlap. These are multi-hop riddles whose surface
terms deliberately do not appear in the answer documents. BM25's 0.059 is not a
bug and not a corpus problem — it is the benchmark working as designed, and it is
the reason the dense arm matters.

### Unfinished

The dense index is still building (embedding 100,195 documents at ~40 docs/s on
CPU, per D-011). B3 cannot be computed without it, so **the endpoint gate is not
yet decidable**. The calibration script and report exist and are re-runnable; the
report file currently holds a B1-only run and must be regenerated once B3 exists.

### A process note

This run also confirms the value of the smoke test: 30 queries, per-query output,
under a minute. Both bugs would have been invisible in a 138-query aggregate that
finished successfully and produced plausible means.

---

## D-021 — D-011 was right about the CPU wheel and wrong about what that meant; GPU is 60× faster

**Date:** 2026-12-01
**Status:** Active
**Amends:** D-011
**Affects:** `requirements.txt`, the dense index build, any future embedding work

**Context.** D-011 recorded that `pip install torch` succeeds on Python 3.14 and
concluded "dense retrieval is viable, with a caveat". The caveat stated was
tokenisation (256-token truncation). **The CPU-only finding was recorded as a fact
and not treated as a problem** — `torch.version.cuda` was `None`, and that was
written down and moved past.

It was a problem. D-011's own measurement — 40–43 docs/s — made a 100,195-document
index take 41 minutes, and the calibration run needed that index twice (once for
B3, once for any rerun). The cost was accepted rather than questioned.

### The fix

PyPI's Windows wheels for torch are CPU-only at 0.13 GB. The CUDA builds live on
PyTorch's own index, and **cp314 Windows wheels exist there** (`cu126`, `cu128`):

```
pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cu126
```

A second venv (`/.venv-gpu/`, gitignored) avoids disturbing the CPU one:

| | CPU venv | GPU venv |
|---|---|---|
| torch | 2.15.0+cpu | 2.14.1+cu126 |
| `torch.cuda.is_available()` | False | **True** |
| device | — | RTX 4060 Ti |
| measured throughput | 40 docs/s | **2,390 docs/s** |
| 100,195-document build | ~41 min | **~0.7 min** |

**60×.** The decision to accept the CPU build cost roughly 40 minutes per rebuild
and bought nothing.

### What this changes

- `requirements.txt` gains the GPU install line and a note that the CUDA wheel is
  not on PyPI.
- Any future embedding or reranker work uses the GPU venv. The CPU venv remains the
  one the validators and the BM25 build use, since none of those touch torch.
- **The truncation caveat from D-011 is unchanged and still live.** The GPU makes
  the embedding step fast; it does not make `all-MiniLM-L6-v2` read more than 256
  tokens. A fast index built on truncated documents is the same wrong index,
  arrived at sooner.

### The process failure worth recording

D-011 measured 40 docs/s and wrote it down as a cost. It never asked whether a
faster path existed — despite the machine having a 16 GB GPU that `nvidia-smi`
reports without being asked. The measurement was correct; the inference drawn from
it ("this is the speed") was not.

**A recorded number is not a justified number.** The right response to "this takes
41 minutes" is to ask what would make it take one, and that question was skipped
because the first attempt had already succeeded and the result was plausible.

---

## D-022 — The dense index was write-bound, then tokenizer-bound; neither was the GPU

**Date:** 2026-12-01
**Status:** Active
**Corrects:** D-021's "60×" figure, which was measured on the wrong input

**Context.** D-021 switched the embedding step to GPU and reported 2,390 docs/s,
extrapolating to a 0.7-minute build. The build then took over nine minutes and was
still at 47%. Three successive storage fixes later it was still degrading.

### What was actually going on

**The 2,390 docs/s figure was measured on 10-word repeated filler.** Real
BrowseComp-Plus documents average **3,315 words** and reach **308,032**.

Three diagnoses were tried in order, and each was wrong for a different reason:

| Attempt | Change | Result |
|---|---|---|
| v1 | SQLite, default journal | ~80/s, degrading |
| v2 | WAL + `synchronous=OFF` | ~130/s, degrading |
| v3 | No primary key during bulk load | ~130/s, degrading |

The monotonic degradation pointed at a per-row cost. But after moving to a pure
numpy array — no database at all — throughput *still* degraded from 130/s to 88/s.
That ruled out storage.

**The real cause was the tokenizer.** `all-MiniLM-L6-v2` has `max_seq_length=256`.
Feeding it a 308,032-word document means tokenising the whole thing and discarding
all but 256 tokens. Measured on 1,024 real documents:

| Input | Throughput |
|---|---|
| full documents | 127 docs/s |
| truncated to 1,000 characters first | **851 docs/s** |

**6.7×, for identical embeddings**, because the tokens past 256 were never used.

### Final

```
109 s for 100,195 documents (923 docs/s)
dense.npy  154 MB  (100195, 384) float32, L2-normalised
dense.json docid list + build metadata
```

Stable through the whole run, no degradation.

### The mistake worth naming

D-021 measured 40 docs/s on CPU and correctly concluded GPU would be faster. It
then benchmarked the GPU on **synthetic filler** and reported 60×, which was true
of the filler and false of the corpus. The extrapolation was never checked against a
real document.

**A benchmark on synthetic input is a benchmark of the synthetic input.** The
document-length distribution is a property of the dataset, and it was available —
`BCP_Decode_Report.md` had already recorded the corpus shape — and nobody looked at
it before extrapolating.

D-021's "60×" is therefore withdrawn. The honest figures are: **CPU ~40 docs/s on
real documents, GPU ~923 docs/s with pre-truncation, ~5× faster than the original
CPU build at a third of the wall time** — the bulk of the gain came from truncation,
not from the GPU.

### Consequence for the index itself

The index is built on the **first 1,000 characters** of each document. Given
`max_seq_length=256` this is not a loss: the model was always going to read about
1,000 characters. What D-011 called a "caveat" and deferred is now a concrete,
recorded property of every vector in the index, and `dense.json` records the
truncation alongside the model and dimension so a later reader cannot mistake it
for a full-document embedding.

---

## D-023 — Endpoint selected: `gold_relative_coverage`, low band, on all 830 queries

**Date:** 2026-12-01
**Status:** **Active — this closes the Week 2 endpoint decision gate**
**Affects:** `evaluation_protocol.md` §2.1, `hypotheses.md`, `mde_protocol.md`

**Result.** B3 gold recall at K = 10 is **0.0703** on the full 830-query benchmark.

| Band | Range | Selected |
|---|---|---|
| **low** | < 0.60 | ✅ 0.0703 |
| middle | 0.60 – 0.85 | |
| high | > 0.85 | |

**Primary endpoint for Phase 1: `gold_relative_coverage`.**

### The measurements

| K | B1 (BM25) | B3 (hybrid) |
|---|---|---|
| 5 | 0.0489 | 0.0450 |
| 10 | 0.0596 | 0.0703 |
| 20 | 0.0760 | 0.0964 |
| 50 | 0.1093 | 0.1520 |
| 100 | 0.1386 | 0.2135 |

Two things worth stating rather than leaving in the table:

**Hybrid is only 1.18× BM25 at K=10.** It reaches 1.54× by K=100. The dense arm
earns its place, but the margin at the operating point is narrow. A calibration
that reported only K=100 would have overstated the retriever's quality.

**Nothing saturates.** At K=100 — the deepest point measured — 79% of gold
documents remain unretrieved. The endpoint has room everywhere in its range, which
is the reassuring reading and the one the low band licenses.

### Gold distribution

Mean **2.90** gold documents per query, median 2, and **32.5%** of queries with
exactly one. The mean matches SPEC §5.1 exactly, which independently confirms that
the decode and gold extraction are correct end to end.

The single-gold third is why the gate has a middle band: on those queries coverage
is binary. The low band being selected means the endpoint is not asked to
discriminate on a metric that is 0-or-1 for a third of the data.

### What is now fixed

- The primary metric, and its definition in `evaluation_protocol.md` §2.1.
- The variance the MDE analysis will use (`mde_protocol.md` step 2).
- The paired quantity in `evaluation_protocol.md` §5.

Per `endpoint_decision_gate.md`, changing the endpoint from here requires a
DECISIONS entry stating which earlier results it invalidates. There are no earlier
results yet, which is the point of deciding it now.

### Caveats carried

1. **B3 here is fused but not reranked.** The config specifies a cross-encoder
   reranker. Reranking can only raise recall, and would need an **eightfold**
   improvement to cross the 0.60 boundary. Not measured; stated.
2. The dense index reads the first 1,000 characters of each document (D-022).
3. One embedding model, no sensitivity analysis.

---

## D-024 — MDE analysis: the design can detect a ~2-point coverage difference

**Date:** 2026-12-01
**Status:** Active
**Affects:** `Evaluation_Protocol_v1.md` pre-registration, Gate 5, the pilot design

*Numbers filled in after the run below; see `datasets/audit/reports/mde_analysis.json`
for the authoritative values.*

**Context.** SPEC §10.1 and `mde_protocol.md` require the minimum detectable effect
to be estimated before the pilot, because a design that cannot detect its own
hypothesis is a design that reports "no effect" either way.

**What this analysis does differently from the obvious approach**, and why it
matters:

1. **It uses the paired variance.** The calibration measured B1 and B3 on the same
   830 queries, so their errors are correlated. Using two independent standard
   deviations would overstate the noise and inflate the MDE — which is the
   expensive direction, because it can produce a false "underpowered" conclusion
   and lead to a design change that was not needed.
2. **It measures the MDE at four comparison counts** (3, 6, 12, 21) rather than
   taking 12 as given. `mde_protocol.md` names "reduce the comparison count" as the
   preferred lever when the MDE is too large; pricing that lever turns advice into
   a decision.
3. **The Holm implementation is verified against a plain loop** on 2,000 random
   p-value matrices, and its family-wise error rate is checked to be ≈0.05 under
   the global null. A multiplicity correction that is subtly wrong changes the MDE
   silently.

**The effect size this is judged against** is the one input the analysis cannot
derive. `mde_protocol.md` allows either a literature prior or a stated judgement,
and requires it be fixed in advance. The working figure is **2 coverage points**,
on the grounds that a smaller difference would not survive the judge noise SPEC
§9.6 already flags as fatal. That figure is recorded here so the judgement is
visible and arguable rather than implicit.

### The run

`MDE_Analysis.md`, `mde_analysis.json`. Measured on all 830 calibration queries.

| | |
|---|---|
| Paired sd (B3 − B1) | 0.1682 |
| **MDE at m=12, 80% power, α=0.05** | **2.17 coverage points** |
| MDE if the unpaired variance were used | 3.75 points |
| Pre-declared threshold | 2.0 points |

**2.17 > 2.00 — the design as specified does not meet its power target.** By
`mde_protocol.md` step 5 that requires action before any experiment runs.

### The levers, tested rather than argued

**Reducing the comparison count fails.** 12 → 3 comparisons buys 0.28 points
(2.17 → 1.89). The protocol names this as the preferred lever; measured, it is
neither effective nor cheap.

**Stratification fails, and in an instructive way.** 79% of the paired signal comes
from the 1-gold stratum — which has the *worst* MDE, 5.66, because single-gold
coverage is binary and its sd is 0.25. The best-powered stratum (4+ gold) carries
−1.6% of the signal. **Stratification concentrates the effect and destroys the
power simultaneously.** This was the intuitively obvious fix and it is wrong.

**Changing the metric works but costs D-023.** `any_gold_retrieved` is binary with
a 13.4% base rate; McNemar on B1/B3 gives B3-only 36, B1-only 22, p = 0.087 at
n=830. A better-behaved metric, but it reopens an endpoint decision made the
previous day.

### What reframes the whole result

**The MDE is computed for the wrong comparison.** B3 − B1 pairs two unrelated
retrievers (correlation 0.666). The experiment pairs B11 against B9 and B10, which
share retriever, reranker, corpus and model — their paired sd should be much
smaller:

| Paired sd | MDE | Scenario |
|---|---|---|
| 0.1682 | 2.17 | as measured |
| 0.0841 | **1.08** | half of it |
| 0.0420 | 0.54 | a quarter |

**The design's power depends on a quantity that cannot be measured until B9
exists, and the available proxy is an upper bound.**

### Decision

**Do not change the endpoint yet.** Option B rests on a variance the experiment
probably will not have, and D-023 was fixed one day ago. Reopening it to fix a
possibly-nonexistent problem is worse than the problem.

**Build B9 and B10, then measure their paired variance on 150 queries.** About $30
in model calls and a day of implementation. The outcome is decidable:

- paired sd ≤ ~0.10 → MDE < 1.3 → **D-023 stands unchanged**
- paired sd ≈ 0.17 → MDE 2.17 → **Option B required, D-023 reopened**

That question is empirical, not analytical, which is why this analysis stops
there rather than picking a redesign.

---

## D-025 — B9 and B10 are implemented; the paired-variance measurement is blocked on credentials

**Date:** 2026-12-01
**Status:** **Blocked** — implementation complete, measurement not run
**Affects:** D-023, D-024, ADR-005, Gate 3b

**Context.** D-024 concluded that the design's MDE (2.17 coverage points) was
computed on the wrong comparison, and that measuring B9 − B10's paired variance
would decide whether the endpoint decision stands.

### What was built

**`evidence_rag/core/loop.py`** — the file ADR-005 exists for. One loop, memory as
a strategy, capabilities as a declared set that generates the tool list.

**`evidence_rag/core/llm.py`** — the ADR-004 client: content-addressed cache keyed
on model version + prompt + params + tool set, so a cache hit cannot come from a
different model.

**`experiments/pilot/run_b9_b10_pilot.py`** — the measurement itself.

**`evidence_rag/tests/test_loop_contract.py`** — 8 tests, all passing, none
requiring a model.

### ADR-005's central claim is now tested, not asserted

The risk ADR-005 named was specific: if the memory contract is wide, B9 can satisfy
it with empty implementations and thereby *possess* the structured-state
capability while nominally lacking it.

`test_b9_memory_has_no_structured_methods` asserts that `ScratchpadMemory` has no
`gaps`, `subquestions`, `coverage`, `contradictions` or `unresolved_gaps`
attribute. The absence is structural. If a future change adds one, that test
fails, which is the only way this guarantee survives future edits.

Three further tests cover the other contracts:

- B9 and B10 differ by exactly `{"dedup_blacklist"}` (SPEC §7's "one rule")
- both hold the **full** action space (ADR-005 criterion: otherwise the comparison
  measures tool access as well as structure)
- B10's rule is verified end to end through the loop: on a retriever that always
  returns the same documents, B9 runs all three rounds and B10 stops with
  `no_new_documents` after one

And `test_no_state_derivable_by_flag` covers Gate 4's requirement: the
unstructured counterpart comes from `memory_kind="none"`, not from a second
implementation.

### What did not happen

**The measurement.** This machine has no `ANTHROPIC_API_KEY` and no other
configured credential. The pilot refuses to run:

> REFUSING TO RUN: no ANTHROPIC_API_KEY.
> This pilot measures between-condition variance. A stub makes every condition
> identical and yields a variance of zero, which would certify the design falsely.

That refusal is deliberate and is the important design choice here. Every other
part of this project degrades safely when something is missing; this measurement
does not. A stub decision function produces **paired sd = 0**, a perfect MDE, and
a false green light on the endpoint decision. Refusing is the only safe behaviour.

The code path was verified to reach the API by supplying a deliberately invalid
key: it produced a 401 from the gateway, which confirms everything up to the
credential check works.

### Consequence

**D-023 remains open** and D-024's decision (do not change the endpoint yet)
remains the correct posture. Neither can be resolved without a model.

Two things are now known that were not:
1. The loop satisfies SPEC §8 and Gate 4, verified by test.
2. The pilot costs about $30 and is one command away.

### What the measurement would settle

| paired sd (B10 − B9) | MDE | outcome |
|---|---|---|
| ≤ 0.10 | < 1.3 points | D-023 stands unchanged |
| ≈ 0.17 | ≈ 2.17 points | Option B required, D-023 reopened |
| between | — | compute and judge |

Nothing else in Phase 1 is blocked on this. Week 1's remaining item is RAPTOR,
Week 2's remaining items need no model, and MuSiQue's audit is untouched.

---

## D-026 — MuSiQue audit: clean data, but it is a reading task, not an open-domain corpus

**Date:** 2026-12-01
**Status:** Active
**Affects:** Gate 2b, `evaluation_protocol.md` §4.2, the two-benchmark design

**Context.** Gate 2b requires MuSiQue to be reproducible with usable
evidence-level annotations. Both splits were downloaded and audited in full —
2,417 dev and 19,938 train records.

**All four structural checks pass on every record.** Decompositions parse, hop
counts agree across two independent encodings (the id prefix and the
decomposition length), every supporting index resolves, every hop reference points
at an earlier step.

### The finding that matters more than the pass

**MuSiQue-Ans ships as a 20-paragraph reading task, not an open-domain corpus.**
Each record carries its own list of ~20 paragraphs, and the gold is 2.65 of them
on average — the `paragraph_support_idx` values from the decomposition.

That is a different object from BrowseComp-Plus's gold, which is 2.9 documents
from a shared 100,195-document corpus, and the difference is not cosmetic:

- In BCP, retrieval searches the corpus. In MuSiQue-Ans, the 20 paragraphs *are*
  the retrieval set.
- Paragraphs have no stable identity beyond their index within a question. Two
  questions can cite the same Wikipedia article at different indices.
- Coverage over a 2.65-paragraph gold set in a 20-item pool is not comparable to
  coverage over 2.9 documents in a 100,195-item pool.

**So MuSiQue cannot be used as an open-domain retrieval benchmark without
assembling a corpus and mapping paragraphs into it.** That is real work the
dataset does not do, and it changes what the second benchmark measures.

SPEC §4.3 already forbids pooling across environments. This gives that
prohibition a concrete second case.

### Hop distribution — and which split to use

| Split | 2-hop | 3-hop | 4-hop |
|---|---|---|---|
| dev | 1,252 (51.8%) | 760 (31.4%) | 405 (16.8%) |
| train | 14,376 (72.1%) | 4,387 (22.0%) | 1,175 (5.9%) |

**Dev has nearly three times the 4-hop share.** `evaluation_protocol.md` §4.2
requires hop-stratified reporting, and MuSiQue's whole value here is the hop
dependency, so **stratified analysis should run on dev.** Pooling the splits would
average away exactly the property the benchmark was chosen for.

### Gate 2b cannot pass as written

| Criterion | Status |
|---|---|
| Decompositions parse, with a stated validation rate | **Met — 22,355/22,355** |
| 2/3/4-hop distribution reported | **Met** |
| Unanswerable contrast questions excluded from answer-EM | **Not met** |
| Index buildable | **Not applicable** — there is no corpus |

The third criterion assumes a property of MuSiQue that **MuSiQue-Ans does not
have**: all 22,355 records are `answerable: true`. The contrast questions live in
MuSiQue-Full, a different distribution which was not downloaded. The audit's
B-MQ-04 "passes" only in the sense that the flag parses; it verifies nothing about
unanswerable questions because there are none.

That is an audit failure of the criterion, not of the dataset. Either MuSiQue-Full
is audited or Gate 2b's third criterion is restated — and restating a gate is a
spec change requiring more than an audit.

### Two check bugs, both found by the data

**The id-prefix regex was wrong.** First run reported every dev record as 2-hop
while the decompositions said otherwise. The prefixes are `2hop`, `3hop1`,
`3hop2`, `4hop1`, `4hop2`, `4hop3`, and the regex only matched the bare `2hop`
form. After the fix the two encodings agree exactly — a real consistency result,
because they are independent.

**"#9 Dream" is a song title.** Two train records cite a Lennon song beginning
`#9`; a regex counting `#(\d+)` read it as a reference to a ninth step in a 2-hop
question. Requiring an operator after the reference removes both.

Neither changed a verdict. Both would have put a wrong number in a report.

---

## D-027 — MuSiQue-Full audited: contrast questions are paired, and the test split has no labels

**Date:** 2026-12-01
**Status:** Active
**Affects:** Gate 2b (now passing as a data question), `evaluation_protocol.md`, the choice of split

**Context.** D-026 established that Gate 2b's third criterion — unanswerable
contrast questions identifiable and excludable — could not be checked because
MuSiQue-Ans contains none. The full official archive was downloaded (272 MB,
Google Drive, from `StonyBrookNLP/musique`) and both labelled splits audited.

### The structure, measured

Every Full id appears **twice**: once `answerable: true`, once `false`, with:

| | dev | train |
|---|---|---|
| pairs | 2,417 | 19,938 |
| identical question text | 2,417 | 19,938 |
| identical answer string | 2,417 | 19,938 |
| identical decomposition | **0** | **0** |

**A contrast question is not a question with no known answer.** It is a question
whose evidence has been withheld from the supplied paragraph list, while the answer
field still names what the answer would be. The pair differs only in which
paragraphs support it.

**That makes the exclusion load-bearing.** An answer-EM metric ignoring
`answerable` would score a correctly-declined question as *wrong*, because the
reference answer sits in the record. A system that reliably abstains would be
penalised on half the benchmark. This is not a scoring detail; it is the difference
between measuring abstention and punishing it.

The hop distributions of the answerable and unanswerable halves are identical at
every level (dev 1252/760/405 both), which is what a paired contrast requires and
which makes the contrast half a free stratified control.

### The test split is unlabelled

`musique_full_v1.0_test.jsonl` (4,918 records) carries **only** `id`, `paragraphs`,
`question`. No answer, no decomposition, no `answerable`. `musique_ans_v1.0_test`
is the same.

**MuSiQue's test split cannot support any evaluation this project does.** Answer EM
needs answers; the exclusion needs the flag; hop stratification needs the
decomposition. **Phase 1 must evaluate on dev** — 2,417 labelled records, not the
~5,000 the file sizes suggest.

### Licence corrected

The repository's `LICENSE` is **CC BY 4.0**, not the "likely MIT or CC" recorded in
`license_matrix.md`. That is permissive-with-attribution, **not share-alike**, so
the derived-artefact problem that applies to HotpotQA does not apply here. The
paragraphs are Wikipedia text under its own terms; since the corpus is not
redistributed, attribution suffices.

### The split decision

`evaluation_protocol.md` §4.2 requires hop-stratified reporting. Dev has 16.8%
4-hop against train's 5.9% — **nearly three times the share**, and hop dependency
is the entire reason MuSiQue was chosen. Stratified analysis runs on **dev**.

That also resolves a conflict D-026 raised: dev is both the more useful mixture and
the only labelled split, so there is no trade-off between them.

---

## D-028 — MuSiQue will be used open-domain, over a constructed corpus

**Date:** 2026-12-01
**Status:** Active — **decision taken, corpus not yet built**
**Affects:** the two-benchmark design, `evaluation_protocol.md` §4, Week 5 pilot scope

**Context.** MuSiQue-Ans ships as a 20-paragraph reading task: every record carries
its own paragraph list and the gold is 2.65 of them. That is a different object
from BrowseComp-Plus's gold, which is 2.9 documents from a shared 100,195-document
corpus. Two options, both measured before choosing.

### The measurement

| Measure | Value |
|---|---|
| paragraph slots in Ans dev | 48,315 |
| **distinct paragraphs after dedup** | **21,100** |
| dedup ratio | 2.29× |
| extrapolated to all splits | **~105,500 paragraphs** |

### Decision: open-domain

**1. It is the only version comparable to BrowseComp-Plus.** A reading-comprehension
MuSiQue measures recall over 20 items; BCP measures recall over 100,195. Reporting
them side by side would invite exactly the comparison SPEC §4.3 forbids. The
project's design assumes a shared controller with separate adapters over *similar*
tasks, not over two different tasks.

**2. The reading-comprehension version has no headroom.** With 18 distractors and
2.65 gold paragraphs, a strong retriever that returns the whole 20-item pool gets
full recall trivially. The K-curve calibration would saturate on the first
measurement. BCP only had usable headroom because its corpus is large; a 20-item
pool has none.

**3. The build is one day and fixes a subtler defect.** Dedup by `(title, text)`,
write ~105K rows, reuse `BM25Store`. Without dedup, the same paragraph carries a
different index in every question that cites it, so "retrieve this paragraph" has
multiple valid answers and coverage is ambiguous.

### What it costs

The hop structure becomes partly indirect. In the reading version, a hop's missing
evidence is missing *from the supplied list* and the decomposition names which
paragraph it would have been. Open-domain, the evidence is missing because
retrieval failed — which is the real question, but it means
`paragraph_support_idx` must be mapped to global corpus ids before any hop-level
analysis.

That mapping is mechanical: `musique_audit.py` already confirms every index
resolves (22,355/22,355) and the dedup key is exact. It is a build step, not a
research question.

### Recommendation on what to evaluate

1. **MuSiQue-Full dev** (2,417 ids × 2 = 4,834 records), not Ans — Ans has no
   contrast questions, and abstention is the thing this benchmark is uniquely good
   for.
2. **Open-domain over the constructed corpus**, reported separately from BCP.
3. **Answerable exclusion applied**, with the rule stated: unanswerable records are
   scored on abstention, not on answer EM.

### Status

**Blocked on a build, not on a decision.** The corpus does not exist yet. It is
approximately 105K paragraphs — the same order as BrowseComp-Plus, so the same
BM25 store indexes it and the same calibration script applies.

Nothing in Week 5 can run on MuSiQue until that corpus exists.

---

## D-029 — MuSiQue open-domain corpus built: 139,416 paragraphs, every gold maps

**Date:** 2026-12-01
**Status:** Active
**Implements:** D-028

**The build.** Every split of Ans and Full, deduplicated by
`(title, paragraph_text)`, docid = `mq-<sha256(key)[:16]>` so rebuilds are
identical. **139,416 distinct paragraphs**, indexed with the same `BM25Store` as
BrowseComp-Plus. Index 110 MB.

The total came in 33% above the earlier estimate of ~105,500, which had been
extrapolated from dev's dedup ratio. The Full splits contribute paragraphs the Ans
splits never show, and the estimate predated reading dev/test.

**Every gold paragraph maps. 126,035 of 126,035 across all four labelled splits.**

| Split | Gold | Found | Coverage |
|---|---|---|---|
| full_dev | 9,133 | 9,133 | 1.000000 |
| full_train | 63,885 | 63,885 | 1.000000 |
| ans_dev | 6,404 | 6,404 | 1.000000 |
| ans_train | 46,613 | 46,613 | 1.000000 |

### Finding 1 — the contrast mechanism is a `null`, and the schema cannot express it

Every unanswerable record has at least one `paragraph_support_idx: null` — 3,675
such steps in Full-dev, 29,341 in train; the answerable halves have none. **That is
how MuSiQue encodes "this hop has no supporting paragraph in the supplied list."**

The earlier Full audit counted decomposition *length* and never looked at the index
values, so this was invisible. The first run of the corpus-mapping script crashed on
it (`'>=' not supported between NoneType and int`), and the crash was the finding.

**Consequence, and it is a real gap:** `evidence_state_schema_v0.json` has no way to
represent a hop that cannot be supported. `depends_on` is a list of ids, and
`supported_claims[].evidence_ids` must be non-empty. A contrast question is exactly
the case where a hop is unsupportable — and it is the case MuSiQue was selected for.

`evidence_state_schema_v0.json` needs a representation for this before contrast
questions can be modelled. Recorded as an open item rather than patched in place,
because the right form is a design question (a nullable support status per hop? a
gap type?) and not an obvious one.

### Finding 2 — the two annotations agree perfectly

The dataset annotates support twice: `is_supporting` per paragraph, and
`paragraph_support_idx` in the decomposition. Checked against each other on all
**67,065 records: zero mismatches.**

A builder trusting only one would inherit whatever the other said. Both agree, so
either is authoritative.

### Finding 3 — 541 records have zero supporting paragraphs, correctly

`records_with_all_gold_present` is 4,293 of 4,834 in Full-dev, not all of it. The
541 difference is exactly the bucket of records with zero `is_supporting`
paragraphs — unanswerable cases where *no* hop is supported. Strongest contrasts in
the dataset, not a defect.

### What the corpus is not

It is **139K dataset-derived paragraphs**, every one present because some question
needed it or drew a distractor from it. That is a *closed* corpus in the same sense
BrowseComp-Plus is — negatives mined around the questions, which SPEC §5.9 already
flags as a construction-bias concern. It is not a genuine open-domain corpus and
must not be described as one.

Retrieval difficulty is also untested against the reading version: 18 distractors
there, 139,416 candidates here. The calibration will show by how much.

### Next

Run the same K-curve calibration on MuSiQue. Its endpoint band is unknown and its
gold counts differ from BCP's (2.65 paragraphs against 2.90 documents), so
`gold_relative_coverage` needs its own calibration rather than inheriting BCP's.

---

## D-030 — MuSiQue calibration: low band, but near the boundary, and its MDE passes

**Date:** 2026-12-01
**Status:** Active
**Affects:** D-023 (endpoint), D-024 (MDE), the two-benchmark design

**Calibration.** 2,417 answerable records of MuSiQue-Full dev, over the constructed
139,416-paragraph corpus. 2,417 contrast records skipped (null support indices).

**B3 recall at K=10: 0.4887 → low band → `gold_relative_coverage`.** Same endpoint
as BrowseComp-Plus, so the two-benchmark design does not split into two endpoints.

| K | B1 | B3 |
|---|---|---|
| 5 | 0.3732 | 0.4109 |
| 10 | 0.4256 | **0.4887** |
| 20 | 0.4756 | 0.5592 |
| 50 | 0.5383 | 0.6329 |
| 100 | 0.5825 | 0.6695 |

### The band is thin

B3 reaches **0.5592 at K=20** — 0.041 below the 0.60 boundary — and **0.6329 at
K=50**, inside the middle band. The rule is defined at K=10, so `low` is correct,
but MuSiQue **sits near the boundary rather than comfortably below it**, unlike BCP
at 0.0703.

**This is the decision most likely to change when B3 is built with its reranker.**
Reranking can only raise recall, and a 0.11 improvement at K=10 would move MuSiQue
into the middle band. The reranker is not implemented (both calibrations used RRF
only), so this is stated rather than resolved.

### The two benchmarks are not the same problem — by a factor of 7

| | BrowseComp-Plus | MuSiQue |
|---|---|---|
| B3 recall@10 | **0.0703** | **0.4887** |
| gold per query | 2.90, **32.5% single-gold** | 2.65, **0% single-gold** |
| gold = hop count | no | **yes, exactly** |
| queries at full coverage | 3.5% | 14% |

BCP's queries are riddles whose surface terms do not appear in the answer documents.
MuSiQue's supporting paragraphs restate enough of the question that BM25 finds a
third by lexical match alone. **A method improving BCP by 3 points and MuSiQue by 1
has not improved by 2 on average** — it has done different things at different
difficulties. This makes SPEC §4.3's prohibition quantitative.

### MuSiQue's MDE passes where BCP's did not

| | BCP | MuSiQue |
|---|---|---|
| paired sd (B3−B1) | 0.1682 | **0.2269** |
| n | 830 | 2,417 |
| **MDE at m=12** | **2.17** | **1.71** |
| against a 2.0 threshold | **fails** | **passes** |

MuSiQue has a larger paired sd but nearly three times the queries, and its outcome
distribution is far less degenerate — 7 distinct values instead of binary-ish, with
only 11% of queries at zero against BCP's 86.6%.

**So the design is sound on MuSiQue and questionable on BCP.** That inverts the
expected picture: the harder benchmark is the one whose power is in doubt.

**One reading worth resisting:** this does not mean MuSiQue is the better benchmark.
It means MuSiQue's *measurement instrument* is finer, because its questions are
easier for the retriever. A benchmark can be well-powered and still be less
informative about the thing ESAR claims to do.

### Gold counts differ in kind

**MuSiQue has zero single-gold queries** — gold count equals hop count exactly
(1,252 / 760 / 405). Every query is missing at least one supporting paragraph even
when fully solved, which is what hop structure means. BCP has 32.5% single-gold
queries where coverage is binary, and that is the direct cause of its wide MDE.

### Caveats

1. **B3 is fused, not reranked**, in both calibrations. The band decision for
   MuSiQue is the one most likely to flip.
2. **The corpus is dataset-derived** (D-029) — 139K paragraphs, each present
   because some question needed it. Easier than an unrestricted corpus.
3. **Dev only** (D-027: test unlabelled).
4. The comparison-count lever remains weak: MuSiQue m=12 → m=3 buys 0.21 points.
