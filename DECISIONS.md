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
