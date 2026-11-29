# Decision register

Ten decisions the architecture review must make. Each entry states the decision
point, the options, the criteria that distinguish them, what the specification
already fixes, and what it leaves open.

**No recommendations are recorded here.** Naming a preferred option would
prejudge the review, and the point of the brief is that the review is still
open. Where the specification narrows the field, that is stated as a constraint
rather than as a preference.

---

## A-01 — Package and process structure

**Decision point.** Is this a single installable package, a layered
controller/adapter split, or a set of services?

**What the specification fixes.** SPEC §4.3 requires a shared Research Controller
with separate Retrieval Adapters per environment. That is a *conceptual* layering,
and it does not by itself require a particular package layout.

**Options.**

| Option | Shape | Cost |
|---|---|---|
| Single package, internal modules | One distribution; controller and adapters are modules | Lowest build cost; the §4.3 boundary is honour-system |
| Layered packages | Separate distributions or top-level packages for controller, adapters, evaluation | Enforces the §4.3 boundary; more plumbing |
| Services | Adapters as processes behind an interface | Enables independent scaling; most cost, least Phase 1 benefit |

**Criteria.**

1. Does it make C-4 (shared loop for B9/B11) natural or awkward?
2. Does it enforce the §4.3 adapter boundary, or only document it?
3. Can the evaluation pipeline import the controller without importing a specific
   adapter? If not, a benchmark is hardcoded into the pipeline, which SPEC §15
   Task 4 forbids.
4. Build effort against a six-week Phase 1.

**Blocks.** Everything. All import paths derive from this.

---

## A-02 — Retriever interface

**Decision point.** What is the minimal signature every retriever (B1, B2, B3, and
every condition's retrieval) implements?

**What the specification fixes.** `schemas/per_query_result.json`
`retrieval.events[]` records `query_issued`, `returned_docids`, `top_k`, and the
`action_type`. The interface must be able to produce those.

**Options.**

| Option | Signature shape | Cost |
|---|---|---|
| Bare | `search(query, k) -> list[docid]` | Simplest; no scores, no metadata, so no reranking and no `source_metadata` |
| With scores | `search(query, k) -> list[(docid, score)]` | Enables reranking; scores not recorded in the schema |
| With documents | `search(query, k) -> list[(docid, score, metadata, text)]` | Enables `source_metadata` and `used_in_context`; forces a text-retrieval decision early |

**Criteria.**

1. Can B3 (hybrid + reranker) be built on it without a special case?
2. Can `source_metadata` fields be populated, given the config restricts which
   fields a condition may see?
3. Does returning text commit the project to a chunking granularity before A-03
   is decided?
4. Is `top_k` a retriever parameter or a caller parameter? (The calibration
   sweeps K; the conditions run at a fixed K.)

**Blocks.** B1, B2, B3 — and therefore A-05, since the agent loop consumes this.

**Related open question.** Q-05 (is reranking a retrieval call?).

---

## A-03 — Index and corpus storage

**Decision point.** How are 100,195 BrowseComp-Plus documents (2.78 GB) stored and
indexed, and at what granularity?

**What the specification fixes.** The corpus must be identical across conditions
(§7.1) and versioned (`configs/schema.json` `corpus.version`). The document is the
unit in the result schema (`docid`), not a chunk.

**Options.**

| Option | Retrieval unit | Cost |
|---|---|---|
| Document-level, in-memory | Whole documents | Simple; a 2.78 GB corpus may not fit comfortably alongside an index |
| Document-level, on disk | Whole documents | SSD-backed; slower, no memory ceiling |
| Chunk-level | Sub-document | Better retrieval quality; breaks the document-granularity assumption everywhere downstream |

**Criteria.**

1. Does it fit the available machine, and what does the Week 2 calibration need?
2. If chunk-level: how does a chunk map back to a `docid` for the coverage metric?
   The answer must preserve C-2 and leave `gold_relative_coverage` computable.
3. Index build time (feeds D-04 in the audit).
4. Whether the choice is the same for MuSiQue, whose unit is a paragraph.

**Blocks.** Week 2 entirely — the calibration cannot run without an index.

**Note.** Choosing chunk-level is not forbidden, but it interacts with
`terminology.md`'s note that "evidence item" currently means "document". If the
answer is chunks, that term needs revisiting before the schema is used.

---

## A-04 — LLM interface and caching

**Decision point.** What wraps the model, and what is cached?

**What the specification fixes.** Every record carries `model_name`,
`model_version`, and token counts. Every config fixes `temperature` and
`max_output_tokens`.

**Scale that drives this.** 830 queries × up to 11 conditions ≈ 9,000 condition-
query pairs, each with one or several model calls, plus a GPT-4.1 judgement per
pair. Multi-round conditions multiply this.

**Options.**

| Option | Caching | Cost |
|---|---|---|
| Thin client, no cache | None | Re-runs cost full price; a failed run is expensive to restart |
| Client with response cache keyed on (model, prompt, params) | Full | Cheaper re-runs; cache invalidation on prompt change is a correctness risk |
| Client with per-call logging and replay | Replay from log | Best for debugging and triage; most build effort |

**Criteria.**

1. Does caching threaten reproducibility? A cached response from a different
   model version silently violates C-1.
2. How does the runner recover from a partial run (A-08)?
3. Is the cost of the pilot affordable at all, and does that change the sample
   size?

**Blocks.** Nothing structurally; everything financially.

---

## A-05 — The agent loop and memory pluggability

**Decision point.** How do B7, B9, B10 and B11 share one loop, with the memory
representation as a strategy?

**This is the most consequential decision in the register.**

**What the specification fixes.** C-4 and C-5: No-State must share an
implementation with B9 and be derivable by a config flag. SPEC §8 is explicit
that separate codebases confound the comparison.

**What must vary across conditions:**

| Condition | Loop | Memory | Extra capability |
|---|---|---|---|
| B7 | Fixed rounds, same query | None | — |
| B9 | Adaptive, until budget or model stops | Unstructured scratchpad | — |
| B10 | Same as B9 | Same as B9 | Docid blacklist |
| B11 | Adaptive, action chosen from state | Structured state | Gap detection, action selection |

**Options.**

| Option | Shape | Cost |
|---|---|---|
| Loop + strategy | One loop; memory is an interface with two implementations (scratchpad, structured state); extra capabilities are optional mixins or flags | Satisfies C-4/C-5 by construction; the loop must be general enough from the start |
| Loop + hooks | One loop; conditions register pre/post-step hooks | Flexible; hook ordering becomes an implicit spec |
| Separate condition classes | Each condition its own class over a shared traversal helper | Cheapest to start; **fails C-4** |

**Criteria.**

1. **Does No-State fall out of a flag?** If not, C-5 is failed regardless of how
   elegant the design is.
2. Can B7 — which does not adapt — be expressed in the same loop?
3. Where is the policy's action choice made, and can it be swapped by
   configuration rather than subclassing?
4. Does the loop make it *possible* for B9 to use the structured state by
   accident? (B9 must not be able to read a `gap` field, or C-4's boundary leaks.)

**The fourth criterion is subtle and matters.** If the memory strategy interface
exposes `gaps()` and B9's scratchpad returns an empty list, B9 technically has the
capability and the comparison is muddied. The distinction must be structural, not
an empty implementation.

**Blocks.** B7, B9, B10, B11 — and therefore Gate 3b and the entire pilot.

---

## A-06 — Budget enforcement point

**Decision point.** Where is the retrieval-call and token cap enforced?

**What the specification fixes.** C-1: equivalent budgets, enforced rather than
intended. `budget.budget_exceeded` is a recorded field, which implies a run *can*
exceed — so the enforcement point must be able to detect and flag that, not only
prevent it.

**Options.**

| Option | Where | Consequence |
|---|---|---|
| Retriever layer | The retriever refuses to serve a call past the cap | Strong; makes over-budget structurally impossible, but the condition may not know why it failed |
| Orchestration layer | The loop refuses to issue a call past the cap | Weaker; the condition can still call the retriever directly if it has a handle |
| Both | Loop checks, retriever asserts | Redundant but the assertion catches a loop bug |

**Criteria.**

1. Can a condition bypass it? (If yes, C-1 is unenforced.)
2. Does exceeding produce a *record* with `budget_exceeded: true` rather than an
   exception with no record? C-10 requires preserving the failed run.
3. Is token accounting per-call or cumulative, and does the loop know the
   value before or after the call it is deciding on?

**Blocks.** Any condition that runs against a cap — that is, all of them.

---

## A-07 — Evaluation pipeline placement and judge handling

**Decision point.** Is evaluation a separate pass over finished records, or is it
inside the run?

**What the specification fixes.** C-3: coverage and correctness computed
independently. §9.6 requires judge agreement to be reported; §9.6 also prefers
programmatic judges.

**Options.**

| Option | Shape | Consequence |
|---|---|---|
| Separate pass | Runs produce records; a second process judges and fills `judgement` | Clean separation; records are incomplete until judged, so a schema-valid record requires a two-stage pipeline |
| Inline | The run judges as it goes | Simpler; entangles retrieval with judgement, and a judge failure kills the run |

**Criteria.**

1. Does it make it easy to re-judge with a different judge without re-running
   retrieval? (It must — judge comparison is required to report agreement.)
2. Does it keep correctness off the retrieval path (C-3)?
3. How are judge calls cached (A-04)?

**Blocks.** Week 5, and the 2×2 table.

---

## A-08 — Experiment runner

**Decision point.** How are runs executed, parallelised, and resumed?

**What the specification fixes.** C-10: negative results preserved. C-2: every
(query, condition) yields a record.

**Criteria.**

1. **Resumability.** A 9,000-pair run that fails at 80% must resume rather than
   restart. Append-only output is what makes this and C-10 both work.
2. **Determinism boundary.** With a fixed seed, is the output identical? If not,
   the seed is decorative and `execution.seed` misleads.
3. **Concurrency correctness.** Parallel workers writing records must not
   interleave into an invalid file.
4. **Failure isolation.** One query failing must not abort the run, and must
   produce a record saying so rather than a silent gap.

**Blocks.** Gate 3a, and the feasibility of the pilot at all.

---

## A-09 — Are both environments built in Phase 1?

**Decision point.** SPEC §4 requires two environments (local fixed corpus,
external fixed corpus). Phase 1's two benchmarks are *both* external fixed
corpora.

**The question:** does the local environment get built in Phase 1?

**Options.**

| Option | Consequence |
|---|---|
| Build both | Satisfies the §13 tree literally; the local adapter has no Phase 1 consumer |
| Build external only, generalise later | Less work; the adapter interface must still be environment-agnostic, or generalising is a rewrite |
| Build external only, single adapter | Cheapest; likely fails §4.3's intent and certainly fails H4's setup |

**Criteria.**

1. Does any Phase 1 experiment require the local environment? (Currently: no.)
2. Does deferring it force the adapter interface to be BCP-shaped? If the
   interface assumes a single flat corpus, a local multi-document collection may
   not fit.
3. What does H4 need, and is building for it now justified by a hypothesis that
   Phase 1 does not test?

**Note.** This is a genuine specification/product tension: §4 and §13 describe a
two-environment system, and §13's tree lists six dataset directories, while
Phase 1's own gates need two.

---

## A-10 — Determinism and the reproducibility boundary

**Decision point.** What is guaranteed reproducible, and what is merely recorded?

**What the specification fixes.** §14.1 lists what must be recorded; it does not
promise that a re-run reproduces. `execution.deterministic` and `execution.seed`
exist in the config schema for exactly this.

**The honest split:**

| Component | Reproducible? | If not |
|---|---|---|
| BM25 retrieval | Yes, given a fixed index | — |
| Dense retrieval | Yes, given a fixed index and model | Checkpoint version must be pinned |
| Reranking | Yes | — |
| LLM generation | Only with temperature 0 and a fixed model version, and even then not guaranteed | B9/B10/B11 depend on this |
| Agent action selection | **No** — it is an LLM call | The biggest reproducibility risk, and it is in the conditions that matter |

**Criteria.**

1. Which conditions can be honestly marked `deterministic: true`?
2. If B11's action selection is non-deterministic at temperature 0, how many
   repeats are needed per query, and does that multiply the cost by the same
   factor?
3. Does the analysis handle repeated runs per query, or assume one record per
   (query, condition)? The schema currently assumes the latter —
   `comparison_group_id` is not a uniqueness constraint, but the paired analysis
   in `evaluation_protocol.md` §5 assumes one observation per query per condition.

**Point 3 is a real gap.** Repeats are likely necessary for the agent conditions,
and neither the schema nor the protocol currently says how they combine.
