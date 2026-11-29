# Evidence-RAG

Research RAG system for evidence-driven adaptive retrieval.

**Status:** Phase 0 complete — specification, research planning and architecture decided. No code.
**Next:** Week 1 — attempt the torch install (decides whether B2 exists), then read TACER's body.

---

## What this is

A research project on whether explicitly maintaining an **evidence state** and adapting retrieval actions from it improves multi-document reasoning under a constrained retrieval budget. The proposed method is called **ESAR** (Evidence-State Adaptive Retrieval).

The project has two tracks with different success criteria, and they must not be conflated:

- **Product** — a practical research assistant over local knowledge bases and external research sources.
- **Research** — a method paper with a falsifiable contribution, controlled comparisons, and ablations.

Product features are not evidence of an academic contribution.

---

## Where the work currently stands

Phase 0 is complete: the research design has been reviewed, revised, and frozen at v1.1. **Nothing has been implemented.** The repository contains specifications only.

Phase 1 (six weeks) is not yet started. It is a feasibility study — literature, dataset audit, task specification, baselines, pilot, gate review — and its explicit purpose is to decide whether ESAR is worth implementing, not to implement it. The handoff document states this repeatedly and the prohibition is deliberate: do not begin a large autonomous ESAR agent before the Phase 1 gates are cleared.

---

## The question this project is trying to answer

> How can a RAG system dynamically plan and refine retrieval actions based on the evidence already acquired and the information gaps that remain unresolved, in order to improve multi-document reasoning under a constrained retrieval budget?

The answer the project is **not** looking for: "adaptive retrieval beats fixed-round retrieval." That comparison is nearly tautological, because fixed-round retrieval is a deliberately weak control. The comparison that matters is against a **strong LLM agent with the same tools and the same budget that lacks a structured evidence state** (B9), and against **that agent plus a docid blacklist** (B10). If the trivial deduplication baseline captures most of the gain, the contribution is bookkeeping, not a mechanism.

This is the single most important design decision in the project, and it is why the baseline table runs to B11 rather than B8.

---

## Reading order

For anyone picking this up cold:

1. **[docs/spec/v1.1-engineering-handoff.md](docs/spec/v1.1-engineering-handoff.md)** — the current specification. Read the Change Log at the top first; it states what changed from v1.0 and why, in five minutes.
2. **[docs/research/README.md](docs/research/README.md)** — maps every deliverable the spec names to a file and its status, so you can see what is done and what is still a document with nothing behind it.
3. **[docs/architecture/README.md](docs/architecture/README.md)** — the decisions still open, and why nothing has been built.
4. **[docs/reviews/review-of-v1.0.md](docs/reviews/review-of-v1.0.md)** — the review that produced v1.1. Useful for understanding which design choices are load-bearing and which are inherited habit.
5. **[docs/reviews/revision-proposal-v1.0-to-v1.1.md](docs/reviews/revision-proposal-v1.0-to-v1.1.md)** — the applied edit list. Read item B2 if you want to know why SC-RAG is cited but not characterised.

---

## Repository layout

```
docs/
├── spec/
│   ├── v1.0-engineering-handoff.md      # original handoff, as received
│   └── v1.1-engineering-handoff.md      # current; supersedes v1.0
└── reviews/
    ├── review-of-v1.0.md                # review of the v1.0 design
    └── revision-proposal-v1.0-to-v1.1.md # edit list applied in v1.1

schemas/
├── per_query_result.json                # the record every evaluation produces
├── examples/                            # two valid records, one invalid fixture
├── validate.py                          # validates; also asserts the fixture is rejected
└── README.md                            # why the schema is shaped this way

configs/
├── schema.json                          # the per-condition experiment config
├── examples/                            # B3, B9, B10, B11, and one invalid fixture
├── validate.py                          # validates configs and checks family fairness
└── README.md                            # what "equivalent budget" means as a test

docs/research/                           # research planning (see its README for coverage)
├── README.md                            # spec deliverable -> path, with status
├── literature/                          # registry, notes, gap matrix, review
├── problem_definition/                  # research questions, hypotheses, task spec
├── specification/                       # terminology, evidence state v0, actions, evaluation, MDE
├── datasets/                            # audit plan, licence matrix, checks, Gate 2 evidence
└── publication/contribution_boundary.md # what the paper may and may not claim

docs/architecture/                       # architecture: brief + review outcome
├── README.md                            # what the brief was, what the review concluded
├── review.md                            # THE OUTCOME: env facts, cost model, per-decision reasoning
├── adr/                                 # ADR-001..010, one per decision
├── constraints.md                       # hard requirements: violation invalidates results
├── decision_register.md                 # A-01..A-10: the input, preserved with no recommendations
├── open_questions.md                    # Q-01..Q-08: gaps in the spec that block design
└── invariants.md                        # runtime properties, written to become tests
```

**Architecture is decided** ([review.md](docs/architecture/review.md), [ADRs](docs/architecture/adr/)): one package with four layers, scored-docid retriever with a separate document store, SQLite + FTS5 for BM25, a thin cached Anthropic client, one agent loop with memory as a strategy, three-stage evaluation, append-only JSONL runner, external environment only, and repeats for agent conditions. The review also found that **dense retrieval may not be buildable on this machine** — `torch` is not installed, Python 3.14 is the only interpreter, and B2 gates most of the baseline ladder.

`schemas/per_query_result.json` and `configs/schema.json` are the two Week 1 artifacts that land early, because they are the ones every later baseline depends on and the ones that cannot be retrofitted cheaply. Together they cover the two directions of comparability: the schema fixes what a *result* looks like, the config schema fixes what an *experiment* looks like, and `configs/validate.py` turns §7.1's "equivalent budgets" from a promise into a check that fails the build.

```bash
python schemas/validate.py
python configs/validate.py
```

The implementation tree (`datasets/`, `baselines/`, `methods/`, `experiments/`, `evaluation/`, `logs/`, `reports/`) is still deferred; the reasoning is in `DECISIONS.md` D-002.

**Architecture is decided.** `docs/architecture/review.md` records the outcome and `docs/architecture/adr/` holds one record per decision. The decisions were taken against measured environment facts, not preferences.

Two rules from §13 are worth knowing before the tree exists:

- `methods/esar/` starts as a README and a schema file only. The six subpackages in the conceptual architecture are created after Gate 4, not before.
- `schemas/per_query_result.json` is a Week 1 deliverable. Without it, each baseline invents its own log format and the pilot's paired comparisons require re-running everything.

---

## Version history

| Version | Date | Status |
|---|---|---|
| v1.0 | 2026-11-29 | Superseded. Original engineering handoff. |
| v1.1 | 2026-11-30 | **Current.** Applies the full revision list: B9/B10 controls, falsifiable hypotheses, endpoint calibration gate, MDE analysis, tiered ablations, 2×2 outcome reporting, re-sequenced Phase 1. |

Document changes are recorded in `DECISIONS.md`. That file also records the decisions that shape the project but are not part of the specification — the SC-RAG containment decision (D-001), the reasoning for deferring the implementation tree (D-002), and the licensing choice (D-003).

---

## License

Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

The research corpora this project evaluates against are **not** covered by that license and are not redistributed here. BrowseComp-Plus, MuSiQue, HotpotQA and the other benchmarks have their own terms; HotpotQA's CC BY-SA 4.0 obligations in particular attach to derived material.

---

## Known open items

These are recorded so they are not discovered twice:

- **SC-RAG is closed access and cannot be read** (DOI `10.1016/j.ipm.2025.104369`; no abstract in any index, no open copy). The specification handles this by containment rather than by waiting — no priority claim is made over it, its unknown cells are marked unknown, and Gate 1 is decidable without it. If access ever becomes available, §6.1 and the contribution boundary are revised.
- **The primary endpoint is not yet chosen.** It is selected in Week 2 by a measured calibration of how much headroom exists — not by preference. On BrowseComp-Plus, with 2.9 gold documents per query, recall may saturate well before the agent's typical budget, leaving nothing to demonstrate.
- **No minimum detectable effect has been estimated yet.** It is a Week 3 deliverable and it can invalidate the design; that is the point of doing it early.
